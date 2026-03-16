from sandbox.code_executor import CodeExecutor

def test_web_app_detection():
    ex = CodeExecutor()
    assert ex._looks_like_web_app("from fastapi import FastAPI\napp = FastAPI()")
    assert not ex._looks_like_web_app("print(123)")
