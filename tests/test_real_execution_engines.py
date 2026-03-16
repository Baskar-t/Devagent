from autonomous_engine.build_execution_engine import BuildExecutionEngine

def test_build_execution_engine_shape(tmp_path):
    result = BuildExecutionEngine().run(str(tmp_path), {"platform": "cloud"})
    assert "status" in result
    assert "commands" in result
