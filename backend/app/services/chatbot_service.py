"""Motor local del Chatbot (palabras clave + TF-IDF + similitud coseno).

Opera 100% de manera local con Scikit-learn y SQLite, sin APIs externas de pago.
"""

import base64
import binascii
import re
import unicodedata

from flask import current_app
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.extensions import db
from app.models import (
    SENDER_BOT,
    SENDER_USER,
    STATUS_CLOSED,
    STATUS_OPEN,
    Category,
    Conversation,
    Message,
    Question,
    User,
)
from app.services.conversation_service import get_conversation_by_id
from app.services.gemini_service import generate_gemini_response
from app.services.safety_service import check_message_safety
from app.utils.errors import APIError
from app.utils.validators import validate_positive_int, validate_required_text

SPANISH_STOPWORDS = {
    "a",
    "al",
    "algo",
    "ante",
    "como",
    "con",
    "cual",
    "cuales",
    "cuando",
    "de",
    "del",
    "donde",
    "el",
    "ella",
    "en",
    "es",
    "esa",
    "ese",
    "eso",
    "esta",
    "este",
    "esto",
    "ha",
    "hay",
    "la",
    "las",
    "le",
    "les",
    "lo",
    "los",
    "me",
    "mi",
    "mis",
    "no",
    "nos",
    "o",
    "para",
    "pero",
    "por",
    "puedo",
    "que",
    "se",
    "si",
    "sin",
    "sobre",
    "son",
    "su",
    "sus",
    "te",
    "tu",
    "tus",
    "un",
    "una",
    "unas",
    "unos",
    "y",
    "yo",
}

FALLBACK_MESSAGE = (
    "No encontré una respuesta exacta para tu consulta en la base de conocimiento. "
    "Intenta reformular tu pregunta con palabras clave más específicas."
)


def normalize_text(text: str) -> str:
    """Convierte a minúsculas, elimina tildes/signos y normaliza espacios."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(
        char for char in decomposed if not unicodedata.combining(char)
    )
    alphanumeric = re.sub(r"[^a-z0-9\s]", " ", without_accents)
    return " ".join(alphanumeric.split())


def _tokenize_for_matching(normalized_text: str) -> str:
    """Filtra stopwords en español conservando respaldo si la cadena queda vacía."""
    tokens = [
        word
        for word in normalized_text.split()
        if word not in SPANISH_STOPWORDS and len(word) > 1
    ]
    return " ".join(tokens) if tokens else normalized_text


def _load_active_candidates() -> list[dict]:
    """Carga preguntas activas con categoría activa y al menos una respuesta activa."""
    stmt = (
        db.select(Question)
        .join(Category, Question.category_id == Category.id)
        .where(Question.is_active.is_(True), Category.is_active.is_(True))
        .order_by(Question.id.asc())
    )
    questions = db.session.scalars(stmt).all()

    candidates: list[dict] = []
    for question in questions:
        active_answers = [ans for ans in question.answers if ans.is_active]
        if not active_answers:
            continue

        primary_answer = next(
            (ans for ans in active_answers if ans.is_primary),
            active_answers[0],
        )

        norm_title = normalize_text(question.title)
        norm_alts = [normalize_text(alt.text) for alt in question.alternatives]
        norm_keywords = [
            normalize_text(kw)
            for kw in question.keywords_list
            if normalize_text(kw)
        ]

        search_docs = [_tokenize_for_matching(norm_title)]
        for alt_text in norm_alts:
            if alt_text:
                search_docs.append(_tokenize_for_matching(alt_text))

        combined_kw = " ".join([norm_title, *norm_keywords]).strip()
        if combined_kw:
            search_docs.append(_tokenize_for_matching(combined_kw))

        candidates.append(
            {
                "question": question,
                "answer": primary_answer,
                "norm_title": norm_title,
                "norm_alts": norm_alts,
                "norm_keywords": norm_keywords,
                "search_docs": [doc for doc in search_docs if doc],
            }
        )

    return candidates


def _compute_keyword_score(norm_query: str, norm_keywords: list[str]) -> float:
    """Calcula la cobertura de palabras clave sobre la consulta normalizada."""
    if not norm_keywords or not norm_query:
        return 0.0

    query_tokens = set(norm_query.split())
    padded_query = f" {norm_query} "

    matches = 0
    for keyword in norm_keywords:
        if f" {keyword} " in padded_query:
            matches += 1
            continue
        kw_tokens = set(keyword.split())
        if kw_tokens and kw_tokens.issubset(query_tokens):
            matches += 1

    if matches == 0:
        return 0.0

    denominator = min(len(norm_keywords), 2)
    return min(1.0, matches / denominator)


def _vectorize_cosine_similarities(
    corpus: list[str],
    tok_query: str,
    **vectorizer_kwargs,
) -> list[float]:
    """Calcula similitudes coseno TF-IDF por documento manejando vocabulario vacío."""
    try:
        vectorizer = TfidfVectorizer(**vectorizer_kwargs)
        matrix = vectorizer.fit_transform([*corpus, tok_query])
    except ValueError:
        return [0.0] * len(corpus)

    return [float(score) for score in cosine_similarity(matrix[-1], matrix[:-1])[0]]


def _compute_tfidf_scores(tok_query: str, candidates: list[dict]) -> list[float]:
    """Calcula la similitud TF-IDF combinando palabras y subcadenas char_wb."""
    corpus: list[str] = []
    doc_owner: list[int] = []

    for idx, candidate in enumerate(candidates):
        for doc in candidate["search_docs"]:
            corpus.append(doc)
            doc_owner.append(idx)

    best_scores = [0.0] * len(candidates)
    if not corpus or not tok_query:
        return best_scores

    word_sims = _vectorize_cosine_similarities(corpus, tok_query, ngram_range=(1, 2))
    char_sims = _vectorize_cosine_similarities(
        corpus,
        tok_query,
        analyzer="char_wb",
        ngram_range=(3, 5),
    )

    for doc_idx in range(len(corpus)):
        owner_idx = doc_owner[doc_idx]
        word_score = word_sims[doc_idx]
        char_score = char_sims[doc_idx]
        blended = max(word_score, 0.55 * word_score + 0.45 * char_score)
        if blended > best_scores[owner_idx]:
            best_scores[owner_idx] = blended

    return best_scores


def evaluate_query(query_text: str) -> dict:
    """Evalúa una consulta contra la base de conocimiento local sin persistir mensajes."""
    norm_query = normalize_text(query_text)
    candidates = _load_active_candidates()

    confidence_threshold = float(
        current_app.config.get("CHATBOT_CONFIDENCE_THRESHOLD", 0.25)
    )
    suggestion_threshold = float(
        current_app.config.get("CHATBOT_SUGGESTION_THRESHOLD", 0.10)
    )

    if not norm_query or not candidates:
        return {
            "matched": False,
            "best": None,
            "confidence_score": 0.0,
            "ranked": [],
            "suggestions": [],
        }

    tok_query = _tokenize_for_matching(norm_query)
    tfidf_scores = _compute_tfidf_scores(tok_query, candidates)

    ranked: list[dict] = []
    for idx, candidate in enumerate(candidates):
        exact_match = (
            norm_query == candidate["norm_title"]
            or norm_query in candidate["norm_alts"]
        )
        if exact_match:
            combined_score = 1.0
        else:
            tfidf_score = tfidf_scores[idx]
            kw_score = _compute_keyword_score(norm_query, candidate["norm_keywords"])
            combined_score = min(
                1.0,
                max(tfidf_score, 0.75 * tfidf_score + 0.35 * kw_score),
            )

        ranked.append(
            {
                "question": candidate["question"],
                "answer": candidate["answer"],
                "confidence_score": round(combined_score, 4),
            }
        )

    ranked.sort(key=lambda item: item["confidence_score"], reverse=True)

    best = ranked[0] if ranked else None
    matched = bool(best and best["confidence_score"] >= confidence_threshold)

    suggestions: list[dict] = []
    for item in ranked:
        if matched and item["question"].id == best["question"].id:
            continue
        if item["confidence_score"] >= suggestion_threshold:
            suggestions.append(
                {
                    "question_id": item["question"].id,
                    "title": item["question"].title,
                    "category_name": (
                        item["question"].category.name
                        if item["question"].category
                        else None
                    ),
                    "confidence_score": item["confidence_score"],
                }
            )
        if len(suggestions) >= 3:
            break

    return {
        "matched": matched,
        "best": best if matched else None,
        "confidence_score": best["confidence_score"] if best else 0.0,
        "ranked": ranked,
        "suggestions": suggestions,
    }


def search_knowledge_base(query_text: str, limit: int = 5) -> dict:
    """Búsqueda inteligente directa sobre la base de conocimiento local."""
    cleaned_query = validate_required_text(
        query_text,
        "q",
        min_length=2,
        max_length=500,
    )
    parsed_limit = validate_positive_int(limit, "limit")
    if parsed_limit > 20:
        raise APIError("El parámetro 'limit' no puede superar 20.", status_code=400)

    evaluation = evaluate_query(cleaned_query)
    suggestion_threshold = float(
        current_app.config.get("CHATBOT_SUGGESTION_THRESHOLD", 0.10)
    )

    results = []
    for item in evaluation["ranked"]:
        if item["confidence_score"] < suggestion_threshold:
            continue
        question = item["question"]
        results.append(
            {
                "question_id": question.id,
                "title": question.title,
                "category_id": question.category_id,
                "category_name": question.category.name if question.category else None,
                "answer": item["answer"].content,
                "confidence_score": item["confidence_score"],
            }
        )
        if len(results) >= parsed_limit:
            break

    return {
        "query": cleaned_query,
        "total": len(results),
        "results": results,
    }


def _derive_conversation_title(message_text: str) -> str:
    """Genera un título legible a partir del primer mensaje del usuario."""
    single_line = " ".join(message_text.strip().split())
    if len(single_line) <= 120:
        return single_line
    return f"{single_line[:117]}..."


ALLOWED_IMAGE_MIMES = {"image/png", "image/jpeg", "image/webp", "image/gif"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


def _parse_optional_image(data: dict) -> tuple[bytes | None, str | None]:
    """Valida y decodifica una imagen opcional enviada en base64."""
    raw_b64 = data.get("image_base64")
    if not raw_b64:
        return None, None
    if not isinstance(raw_b64, str):
        raise APIError("El formato de la imagen es inválido.", status_code=400)

    mime_type = (data.get("image_mime_type") or "").strip().lower()
    if raw_b64.startswith("data:") and ";base64," in raw_b64:
        header, raw_b64 = raw_b64.split(";base64,", 1)
        if not mime_type:
            mime_type = header.replace("data:", "", 1).strip().lower()

    if mime_type not in ALLOWED_IMAGE_MIMES:
        raise APIError(
            "Formato de imagen no soportado. Usa PNG, JPG, WEBP o GIF.",
            status_code=400,
        )

    try:
        image_bytes = base64.b64decode(raw_b64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise APIError("La imagen enviada no es un base64 válido.", status_code=400) from exc

    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise APIError("La imagen no puede superar 5 MB.", status_code=400)

    return image_bytes, mime_type


def ask_chatbot(acting_user: User, data: dict) -> dict:
    """Procesa una consulta (texto y/o imagen), persiste mensajes en SQLite y retorna la respuesta."""
    image_bytes, image_mime_type = _parse_optional_image(data)
    raw_message = data.get("message")
    if image_bytes and (not isinstance(raw_message, str) or not raw_message.strip()):
        message_text = "Analiza esta imagen y explícame qué observas o cómo puedes ayudarme."
    else:
        message_text = validate_required_text(
            raw_message,
            "message",
            min_length=2,
            max_length=1000,
            collapse_whitespace=False,
        )

    raw_conversation_id = data.get("conversation_id")
    if raw_conversation_id is not None:
        conversation_id = validate_positive_int(raw_conversation_id, "conversation_id")
        conversation = get_conversation_by_id(conversation_id, acting_user)
        if conversation.status == STATUS_CLOSED:
            raise APIError(
                "No puedes enviar mensajes a una conversación cerrada.",
                status_code=400,
            )
    else:
        conversation = Conversation(
            user_id=acting_user.id,
            title=_derive_conversation_title(message_text),
            status=STATUS_OPEN,
        )
        db.session.add(conversation)
        db.session.flush()

    recent_history = [
        {"sender_type": msg.sender_type, "content": msg.content}
        for msg in conversation.messages[-10:]
    ]

    user_message = Message(
        conversation_id=conversation.id,
        sender_type=SENDER_USER,
        content=message_text,
    )
    db.session.add(user_message)

    safety_block = check_message_safety(message_text)
    if safety_block:
        bot_message = Message(
            conversation_id=conversation.id,
            sender_type=SENDER_BOT,
            content=safety_block["response"],
            matched_question_id=None,
            confidence_score=0.0,
        )
        db.session.add(bot_message)
        db.session.commit()
        return {
            "conversation": conversation.to_dict(),
            "user_message": user_message.to_dict(),
            "bot_message": bot_message.to_dict(),
            "matched": False,
            "confidence_score": 0.0,
            "response_source": "safety_guard",
            "matched_question": None,
            "suggestions": [],
        }

    evaluation = evaluate_query(message_text)
    knowledge_context = [
        {
            "title": item["question"].title,
            "category_name": (
                item["question"].category.name if item["question"].category else None
            ),
            "answer": item["answer"].content,
        }
        for item in evaluation["ranked"][:5]
    ]

    gemini_reply = generate_gemini_response(
        user_message=message_text,
        history=recent_history,
        knowledge_context=knowledge_context,
        image_bytes=image_bytes,
        image_mime_type=image_mime_type,
    )

    if evaluation["matched"]:
        best = evaluation["best"]
        matched_question = best["question"]
        matched_question_id = matched_question.id
        confidence_score = best["confidence_score"]
        local_content = best["answer"].content
    else:
        matched_question = None
        matched_question_id = None
        confidence_score = evaluation["confidence_score"]
        local_content = FALLBACK_MESSAGE

    if gemini_reply:
        bot_content = gemini_reply
        response_source = "gemini"
    else:
        bot_content = local_content
        response_source = "local"

    bot_message = Message(
        conversation_id=conversation.id,
        sender_type=SENDER_BOT,
        content=bot_content,
        matched_question_id=matched_question_id,
        confidence_score=confidence_score,
    )
    db.session.add(bot_message)
    db.session.commit()

    return {
        "conversation": conversation.to_dict(),
        "user_message": user_message.to_dict(),
        "bot_message": bot_message.to_dict(),
        "matched": evaluation["matched"],
        "confidence_score": confidence_score,
        "response_source": response_source,
        "matched_question": (
            {
                "id": matched_question.id,
                "title": matched_question.title,
                "category_name": (
                    matched_question.category.name
                    if matched_question.category
                    else None
                ),
            }
            if matched_question
            else None
        ),
        "suggestions": evaluation["suggestions"],
    }
