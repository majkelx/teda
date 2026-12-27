from PySide6.QtCore import Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from teda.views.fitsplotzoomed import FitsPlotterZoomed
from teda.painterComponent import PainterComponent


class ZoomViewWidget(QWidget):
    viewportChanged = Signal()

    def __init__(self, fits, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fits = fits
        self._center = None
        figure_layout = QVBoxLayout()
        figure_layout.setContentsMargins(0, 0, 0, 2)
        figure_layout.setSpacing(2)
        self.fig = Figure(figsize=(20, 20))
        #self.fig.tight_layout()
        # self.fig.subplots_adjust(left=0, bottom=0, right=1, top=1, wspace=None, hspace=None)

        self.fits_image = FitsPlotterZoomed(figure=self.fig)
        self.canvas = FigureCanvas(self.fig)

        self.ax = self.fig.add_subplot(111)
        self.ax.set_axis_off()

        # Add PainterComponent for overlay shapes (read-only, no interaction)
        self.painterComponent = PainterComponent(self.fits_image)
        self.painterComponent.setCanvas(self.canvas)
        self.painterComponent.disableInteraction()  # Read-only overlays

        figure_layout.addWidget(self.canvas, 1)
        self.magnification = QComboBox()
        for factor in (2, 3, 4, 8, 16):
            self.magnification.addItem(f"{factor}×", factor)
        self.magnification.setCurrentIndex(self.magnification.findData(4))
        self.magnification.setToolTip("Magnification relative to the main view")
        self.magnification.currentIndexChanged.connect(self.refreshZoom)

        controls = QHBoxLayout()
        controls.setSpacing(6)
        label = QLabel("Magnification")
        label.setBuddy(self.magnification)
        controls.addStretch()
        controls.addWidget(label)
        controls.addWidget(self.magnification)
        controls.addStretch()
        figure_layout.addLayout(controls)
        self.setLayout(figure_layout)
        self.setFixedSize(200, 200)

    def updateFits(self, fits):
        self.fits = fits
        self.fits_image.data = self.fits.data
        if self.fits_image.data is None:
            self._center = None
            return
        self.fits_image.plot()
        self.fits_image.disconnectEvents()
        height, width = self.fits_image.data.shape[:2]
        self.setZoomCenter((width + 1) / 2, (height + 1) / 2)

    def setZoomCenter(self, x, y):
        # Retain the last image position when the cursor moves to the selector.
        self._center = (x, y)
        self.refreshZoom()

    def refreshZoom(self):
        if self._center is None or self.fits_image.data is None:
            return
        zoom = self.fits.zoom * self.magnification.currentData()
        self.fits_image.moveToXYcordsWithZoom(*self._center, zoom, self.fits, idle=True)
        self.viewportChanged.emit()
