"""Smoke tests: the core libraries import and ONNX Runtime has the CPU provider."""


def test_core_libraries_import():
    import cv2
    import numpy
    import onnxruntime

    assert cv2.__version__
    assert numpy.__version__
    assert onnxruntime.__version__


def test_cpu_execution_provider_available():
    import onnxruntime as ort

    assert "CPUExecutionProvider" in ort.get_available_providers()
