"""Run with QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests."""

import unittest

import numpy as np
from PySide6.QtWidgets import QApplication

from teda.views.fitsplot import FitsPlotter
from teda.widgets.zoomViewWidget import ZoomViewWidget


class TestZoomView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.main = FitsPlotter()
        self.widget = ZoomViewWidget(self.main)
        self.widget.fits_image.set_scale_model(self.main.scale_model)
        self.addCleanup(self.widget.close)
        self.main.data = np.arange(120 * 240).reshape(120, 240)

    def test_magnification_relative_to_main_view(self):
        self.main.zoom = 2
        self.widget.updateFits(self.main)
        self.widget.setZoomCenter(100, 50)
        ax = self.widget.fits_image.ax
        self.assertEqual(ax.get_xlim(), (85, 115))  # 240 pixels / (2 × 4)
        self.assertEqual(ax.get_ylim(), (42.5, 57.5))

        # Changing the selector should redraw even after the cursor leaves.
        selector = self.widget.magnification
        for factor in (3, 8, 2, 16, 4):
            with self.subTest(factor=factor):
                selector.setCurrentIndex(selector.findData(factor))
                self.assertEqual(ax.get_xlim(), (100 - 60 / factor, 100 + 60 / factor))
                self.assertEqual(ax.get_ylim(), (50 - 30 / factor, 50 + 30 / factor))
                self.assertEqual(self.main.zoom, 2)

    def test_selection_before_loading_and_across_images(self):
        selector = self.widget.magnification
        selector.setCurrentIndex(selector.findData(3))
        self.widget.updateFits(self.main)
        self.widget.setZoomCenter(20, 30)
        self.assertEqual(self.widget.fits_image.ax.get_xlim(), (-20, 60))
        self.main.data = np.zeros((60, 90))
        self.widget.updateFits(self.main)
        self.assertEqual(self.widget.fits_image.ax.get_xlim(), (30.5, 60.5))
        self.assertEqual(self.widget.fits_image.ax.get_ylim(), (20.5, 40.5))
