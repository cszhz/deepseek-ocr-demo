"""OCR Engine - supports both real and mock modes"""

import time
import logging
from typing import Dict, Any, Optional
from app.config import settings

logger = logging.getLogger(__name__)

class MockOCREngine:
    """Mock OCR engine for testing without GPU"""

    def recognize(
        self,
        image_path: str,
        prompt: str = "<image>\nFree OCR. ",
        base_size: Optional[int] = None,
        image_size: Optional[int] = None,
        crop_mode: Optional[bool] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Mock OCR recognition"""

        logger.info(f"Mock OCR: Processing {image_path}")

        # Simulate processing time
        time.sleep(2)

        # Generate mock result
        mock_text = f"""# Sample OCR Result

This is a mock OCR result for testing purposes.

## Image Information
- File: {image_path}
- Base Size: {base_size or settings.DEFAULT_BASE_SIZE}
- Image Size: {image_size or settings.DEFAULT_IMAGE_SIZE}
- Crop Mode: {crop_mode if crop_mode is not None else settings.DEFAULT_CROP_MODE}

## Recognized Text

Lorem ipsum dolor sit amet, consectetur adipiscing elit.
Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.

### Features:
- High accuracy text recognition
- Support for multiple languages
- Table and formula detection
- Layout preservation

**Total characters**: 234
**Confidence**: 95.8%
"""

        return {
            "text": mock_text,
            "markdown": mock_text,
            "processing_time": 2.0,
            "confidence": 0.958,
            "char_count": 234,
            "word_count": 45,
            "line_count": 15
        }

class RealOCREngine:
    """Real OCR engine using DeepSeek-OCR"""

    def __init__(self):
        """Initialize OCR engine with model"""
        self.model = None
        self.tokenizer = None
        self._load_model()

    def _load_model(self):
        """Load DeepSeek-OCR model"""
        try:
            from transformers import AutoModel, AutoTokenizer
            import torch
            import os

            os.environ["CUDA_VISIBLE_DEVICES"] = settings.CUDA_VISIBLE_DEVICES

            logger.info(f"Loading model: {settings.MODEL_NAME}")

            self.tokenizer = AutoTokenizer.from_pretrained(
                settings.MODEL_NAME,
                trust_remote_code=True,
                cache_dir=settings.MODEL_CACHE_DIR
            )

            logger.info(f"Loading model in bfloat16 precision...")
            self.model = AutoModel.from_pretrained(
                settings.MODEL_NAME,
                trust_remote_code=True,
                use_safetensors=True,
                cache_dir=settings.MODEL_CACHE_DIR,
                torch_dtype=torch.bfloat16,
                device_map="cuda:0"
            )

            self.model = self.model.eval()

            logger.info("✅ Model loaded successfully in bfloat16 precision")

        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

    def recognize(
        self,
        image_path: str,
        prompt: str = "<image>\nFree OCR. ",
        base_size: Optional[int] = None,
        image_size: Optional[int] = None,
        crop_mode: Optional[bool] = None,
        test_compress: bool = False,
        save_results: bool = False
    ) -> Dict[str, Any]:
        """Execute OCR recognition"""

        base_size = base_size or settings.DEFAULT_BASE_SIZE
        image_size = image_size or settings.DEFAULT_IMAGE_SIZE
        crop_mode = crop_mode if crop_mode is not None else settings.DEFAULT_CROP_MODE

        logger.info(f"OCR Recognition: {image_path}")
        logger.info(f"Params: base_size={base_size}, image_size={image_size}, crop_mode={crop_mode}")

        start_time = time.time()

        try:
            import torch

            with torch.no_grad():
                result = self.model.infer(
                    self.tokenizer,
                    prompt=prompt,
                    image_file=image_path,
                    base_size=base_size,
                    image_size=image_size,
                    crop_mode=crop_mode,
                    test_compress=test_compress,
                    save_results=save_results,
                    output_path="/tmp/ocr_output",
                    eval_mode=True
                )

            processing_time = time.time() - start_time

            logger.info(f"✅ Recognition completed in {processing_time:.2f}s")

            return self._parse_result(result, processing_time)

        except Exception as e:
            logger.error(f"❌ Recognition failed: {e}", exc_info=True)
            raise

    def _parse_result(self, result: str, processing_time: float) -> Dict[str, Any]:
        """Parse OCR result"""

        return {
            "text": result,
            "markdown": result,
            "processing_time": processing_time,
            "confidence": 0.95,
            "char_count": len(result),
            "word_count": len(result.split()),
            "line_count": len(result.split('\n'))
        }

# Global singleton instance
_ocr_engine_instance = None

def get_ocr_engine():
    """Get OCR engine instance (singleton pattern)"""
    global _ocr_engine_instance

    if _ocr_engine_instance is None:
        logger.info("🔧 Initializing OCR engine (first time)...")
        if settings.USE_MOCK_OCR:
            _ocr_engine_instance = MockOCREngine()
        else:
            _ocr_engine_instance = RealOCREngine()
        logger.info("✅ OCR engine initialized and cached")

    return _ocr_engine_instance
