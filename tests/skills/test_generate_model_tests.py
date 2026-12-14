from generate_model_tests import build_test_file


def test_build_test_file_substitutes_module_and_fn():
    content = build_test_file("src.models.churn", "predict")

    assert "from src.models.churn import predict" in content
    assert "def test_predict_output_shape" in content


def test_build_test_file_includes_regression_gate_todo():
    content = build_test_file("m", "run")
    assert "test_minimum_performance_regression_gate" in content
    assert "TODO" in content


def test_build_test_file_custom_predict_fn_name():
    content = build_test_file("m", "score")
    assert "from m import score" in content
    assert "score(sample_input)" in content
