"""Текст из техзадания, которое загрузил клиент: PDF, DOCX, TXT. Файл никуда не сохраняем."""
import io
import zipfile
from pathlib import Path

MAX_BYTES = 10 * 1024 * 1024
MAX_UNPACKED = 100 * 1024 * 1024    # защита от архива-бомбы: DOCX это zip
MAX_PAGES = 80


def read(name: str, data: bytes) -> str:
    ext = Path(name).suffix.lower()
    if len(data) > MAX_BYTES:
        raise ValueError("Файл больше 10 МБ")
    try:
        if ext == ".pdf":
            from pypdf import PdfReader
            text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages[:MAX_PAGES])
        elif ext == ".docx":
            from docx import Document
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > MAX_UNPACKED:
                    raise ValueError("Файл слишком большой после распаковки")
            doc = Document(io.BytesIO(data))
            cells = [" | ".join(dict.fromkeys(c.text.strip() for c in row.cells)) for t in doc.tables for row in t.rows]
            text = "\n".join([p.text for p in doc.paragraphs] + cells)
        elif ext == ".txt":
            text = data.decode("utf-8", "replace")
        else:
            raise ValueError("Подходят PDF, DOCX и TXT")
    except ValueError:
        raise
    except Exception as e:      # битые файлы роняют библиотеки десятком разных исключений
        raise ValueError(f"Не удалось прочитать файл ({type(e).__name__})") from e
    if not text.strip():
        raise ValueError("В файле нет текста. Возможно, это скан: нужен файл с текстовым слоем")
    return text
