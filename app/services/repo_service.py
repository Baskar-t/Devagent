import json
from sqlalchemy.orm import Session
from app.models.repo_snapshot import RepoSnapshot
from app.models.repo_symbol import RepoSymbol

def save_repo_snapshot(db: Session, run_id: int, workspace_path: str, summary: dict):
    row = RepoSnapshot(run_id=run_id, workspace_path=workspace_path, summary_json=json.dumps(summary, indent=2))
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

def replace_repo_symbols(db: Session, run_id: int, symbols: list[dict]):
    db.query(RepoSymbol).filter(RepoSymbol.run_id == run_id).delete()
    db.commit()
    created = []
    for s in symbols:
        row = RepoSymbol(
            run_id=run_id,
            file_path=s["file_path"],
            symbol_name=s["symbol_name"],
            symbol_type=s["symbol_type"],
            metadata_json=json.dumps(s.get("metadata", {}), indent=2),
        )
        db.add(row)
        created.append(row)
    db.commit()
    for row in created:
        db.refresh(row)
    return created

def get_latest_repo_snapshot(db: Session, run_id: int):
    return db.query(RepoSnapshot).filter(RepoSnapshot.run_id == run_id).order_by(RepoSnapshot.id.desc()).first()

def get_repo_symbols(db: Session, run_id: int):
    return db.query(RepoSymbol).filter(RepoSymbol.run_id == run_id).order_by(RepoSymbol.file_path.asc(), RepoSymbol.symbol_name.asc()).all()
