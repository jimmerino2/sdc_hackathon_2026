from fastapi import APIRouter, File, HTTPException, UploadFile

from app.resume import service
from app.resume.schemas import ResumeOut
from app.sse import event_stream

router = APIRouter(prefix="/resume", tags=["resume"])

def _read_pdf(file: UploadFile) -> dict:
    data = file.file.read(service.MAX_BYTES + 1)  # one byte over the limit is enough to reject it
    try:
        return service.extract_pdf_text(data)
    except service.ResumeError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


def _resume_out(file: UploadFile, pdf: dict, skills: dict) -> ResumeOut:
    return ResumeOut(
        filename=file.filename,
        page_count=pdf["page_count"],
        char_count=pdf["char_count"],
        top_skills=skills["top_skills"],
        skills=skills["skills"],
        error=skills["error"],
        engine=skills["engine"],
    )


@router.post("", response_model=ResumeOut)
def read_resume(
    file: UploadFile = File(description="The resume as a PDF (max 10 MB)"),
):
    """Read a resume PDF (no login needed). Nothing is saved, so resume_id is null; returns the skills found with a score each, and the top 5."""
    pdf = _read_pdf(file)
    return _resume_out(file, pdf, service.extract_skills(pdf["text"]))


@router.post("/stream")
def read_resume_stream(
    file: UploadFile = File(description="The resume as a PDF (max 10 MB)"),
):
    """Same as POST /resume, but answers as server-sent events so a page can show progress during the wait.

    A bad file is rejected up front with the same status codes as POST /resume. Otherwise each event is a line
    `data: {json}` with a `type`: `read` (page_count, char_count, expected_seconds), `candidates` (count), `engine` (source),
    `thinking` (words so far; about once a second while the model reasons), `skill` (name, score; one per skill
    as the model writes its answer) and finally `result`,
    which carries the same fields as the POST /resume response.
    """
    pdf = _read_pdf(file)

    def work(emit):
        emit({"type": "read", "page_count": pdf["page_count"], "char_count": pdf["char_count"], "expected_seconds": service.expected_seconds()})
        try:
            emit({"type": "result", **_resume_out(file, pdf, service.extract_skills(pdf["text"], on_event=emit)).model_dump()})
        except Exception:  # extract_skills doesn't raise; this is in case it ever does
            emit({"type": "failed", "message": "Something went wrong reading your resume."})

    return event_stream(work)
