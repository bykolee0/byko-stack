def request_public_link(db, project):
    selected = db.current_publication(project)
    return db.enqueue(kind="link", project=project.id, pin=selected.id)

def request_public_pdf(db, project):
    return db.enqueue(kind="public_pdf", project=project.id, pin=None)

def request_draft_preview(db, project):
    return db.enqueue(kind="draft_preview", project=project.id, pin=None)

def render_attempt(db, job):
    live = db.read_draft(job.project)
    if job.kind == "link" and job.pin:
        selected = db.read_snapshot(job.pin)
        return store_link(title=selected.title, body=selected.body,
                          button=live.button, key=job.key)
    if job.kind in ("public_pdf", "draft_preview") or (job.kind == "link" and not job.pin):
        return store_pdf_if_needed(job.kind, live, filename=f"{job.key}.pdf")

def retry_failed(db, job):
    # Reuses the same persisted job id, pin, kind and key.
    db.increase_retry(job.id)
    return render_attempt(db, db.read_job(job.id))
