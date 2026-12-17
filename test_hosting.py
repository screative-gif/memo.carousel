import unittest
from unittest.mock import Mock, patch
from io import BytesIO
from PIL import Image
from hosting import verified

def jpeg(color='purple', **opts):
    buf = BytesIO()
    Image.new('RGB', (1080,1350),color).save(buf,'JPEG', **opts)
    return buf.getvalue()

class HostingTest(unittest.TestCase):
    def test_delivery(self):
        raw = jpeg()
        url = 'https://res.cloudinary.com/demo/test.jpg'
        api = Mock()
        result = dict(secure_url=url, public_id='test.jpg')
        api.upload.return_value = result
        def verify(data):
            with patch('hosting.urlopen',return_value=BytesIO(data)):
                return verified(api,raw,'test.jpg')
        self.assertEqual(verify(raw),url)
        optimized = jpeg(optimize=True)
        self.assertNotEqual(raw,optimized)
        api.upload.assert_called_once_with(raw, public_id='test.jpg', overwrite=False, resource_type='raw')
        with self.assertRaises(ValueError):
            verify(optimized)
        exif = Image.Exif()
        exif[274] = 6
        for bad in [jpeg('red'),jpeg(exif=exif),jpeg(icc_profile=b'different'),raw[:-10]]:
            with self.assertRaises(ValueError):
                verify(bad)
        result['public_id'] = 'other.jpg'
        with self.assertRaises(ValueError):
            verify(raw)
