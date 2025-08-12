from datetime import datetime
from pathlib import Path
import shutil
from typing import List
from prefect import flow, task

from config import NOTES_DIR, STATE_FILE
from utils import load_previous_state, save_state, get_directory_state, get_google_docs_state
from vector_db import add_file_content_to_vector_db, add_google_doc_content_to_vector_db, delete_vectors_for_entity

@task
def detect_file_changes():
    prev_state = load_previous_state(STATE_FILE)
    curr_state, virtual_state, temp_dirs = get_directory_state(NOTES_DIR)

    file_prev_state = {
        path: hash
        for path, hash in prev_state.items() 
        if not path.startswith("gdoc://")
    }

    added = [
        path for path, (_, virtual_path) in curr_state.items()
        if virtual_path not in file_prev_state.keys()
    ]

    updated = [
        path for path, (hash, virtual_path) in curr_state.items()
        if virtual_path in file_prev_state.keys() and file_prev_state.get(virtual_path) != hash
    ]

    # Extract virtual paths from current state
    curr_virtual_paths = {virtual_path for _, virtual_path in curr_state.values()}
    
    deleted = [
        virtual_path for virtual_path in file_prev_state.keys() 
        if virtual_path not in curr_virtual_paths
    ]

    return added, updated, deleted, virtual_state, temp_dirs

@task
def detect_google_docs_changes():
    prev_state = load_previous_state(STATE_FILE)
    docs_state, raw_text = get_google_docs_state()

    doc_prev_state = {
        path: hash
        for path, hash in prev_state.items() 
        if path.startswith("gdoc://")
    }

    added = [
        doc for doc, _ in docs_state.items()
        if doc not in doc_prev_state.keys()
    ]

    updated = [
        doc for doc, hash in docs_state.items()
        if doc in doc_prev_state.keys() and doc_prev_state.get(doc) != hash
    ]

    deleted = [doc for doc in doc_prev_state if doc not in docs_state]

    return added, updated, deleted, docs_state, raw_text

@task
def process_additions(paths, docs, raw_text):
    add_file_content_to_vector_db(paths)
    add_google_doc_content_to_vector_db(docs, raw_text)
    

@task
def process_deletions(paths, docs):
    for path_str in paths:
        delete_vectors_for_entity(Path(path_str))
    
    for doc in docs:
        delete_vectors_for_entity(doc)

@task
def process_updates(paths, docs, raw_text):
    process_deletions(paths, docs)
    process_additions(paths, docs, raw_text)

@task
def cleanup_temp_directories(temp_dirs: List[str]):
    for temp_dir in temp_dirs:
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception as e:
            print(f"Warning: Failed to clean up temp dir {temp_dir}: {e}")

@flow
def nightly_pipeline():
    added_files, updated_files, deleted_files, virtual_state, temp_dirs = detect_file_changes()

    added_docs, updated_docs, deleted_docs, docs_state, raw_text = detect_google_docs_changes()

    print("Added: ", added_docs)
    print("Updated: ", updated_docs)
    print("Deleted: ", deleted_docs)

    if added_files or added_docs:
        process_additions(added_files, added_docs, raw_text)

    if updated_files or updated_docs:
        process_updates(updated_files, updated_docs, raw_text)

    if deleted_files or deleted_docs:
        process_deletions(deleted_files, deleted_docs)
    
    cleanup_temp_directories(temp_dirs)

    virtual_state.update(docs_state)

    save_state(virtual_state, STATE_FILE)

if __name__ == "__main__":
    nightly_pipeline()
