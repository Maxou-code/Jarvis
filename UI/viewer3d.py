import math
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap, QIcon
from PyQt6.QtWidgets import (QFileDialog, QFrame, QHBoxLayout, QLabel, QMessageBox,
                             QPushButton, QSizePolicy, QVBoxLayout, QWidget)

from Core.paths import safe_path
from Tools.charts import compile_plot_expression
from config import SURFACE_RESOLUTION_DEFAULT


def _pan_camera(camera, delta_x, delta_y, viewport_height):
    if viewport_height <= 0:
        return

    position = camera.GetPosition()
    focal_point = camera.GetFocalPoint()
    view_up = camera.GetViewUp()
    direction = tuple(
        focal_point[index] - position[index]
        for index in range(3)
    )
    distance = math.sqrt(sum(component * component for component in direction))
    if distance == 0:
        return
    direction = tuple(component / distance for component in direction)

    right = (
        direction[1] * view_up[2] - direction[2] * view_up[1],
        direction[2] * view_up[0] - direction[0] * view_up[2],
        direction[0] * view_up[1] - direction[1] * view_up[0],
    )
    right_length = math.sqrt(sum(component * component for component in right))
    if right_length == 0:
        return
    right = tuple(component / right_length for component in right)

    if camera.GetParallelProjection():
        world_units_per_pixel = (
            2 * camera.GetParallelScale() / viewport_height
        )
    else:
        world_units_per_pixel = (
            2 * distance
            * math.tan(math.radians(camera.GetViewAngle()) / 2)
            / viewport_height
        )

    offset = tuple(
        -delta_x * world_units_per_pixel * right[index]
        + delta_y * world_units_per_pixel * view_up[index]
        for index in range(3)
    )
    camera.SetPosition(*(
        position[index] + offset[index]
        for index in range(3)
    ))
    camera.SetFocalPoint(*(
        focal_point[index] + offset[index]
        for index in range(3)
    ))


class OffscreenSTLView(QLabel):
    """Rendu VTK hors écran, dimensionné selon l'espace Qt disponible."""

    def __init__(self, mesh, parent=None):
        super().__init__(parent)

        import pyvista as pv

        self._closed = False
        self._last = None
        self._drag_button = None
        self._render_size = None

        self.pl = pv.Plotter(
            off_screen=True,
            window_size=(640, 480)
        )

        self.pl.set_background("#050B12")

        self._mesh_actor = self.pl.add_mesh(
            mesh,
            color="#103746",
            show_edges=True,
            edge_color="#087C9A",
            line_width=2.2,
            smooth_shading=False,
            ambient=0.55,
            diffuse=0.45,
            specular=0.0,
            lighting=True
        )

        self._edges_visible = True
        self.pl.view_isometric()
        self.pl.reset_camera()

        self.setMinimumSize(0, 0)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Ignored
        )

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(
            "background:#050B12; border:none;"
        )

        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # Temporisation du redimensionnement
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.setInterval(60)
        self._resize_timer.timeout.connect(
            self._resize_render_target
        )

        # Premier dimensionnement après insertion dans le layout
        QTimer.singleShot(0, self._resize_render_target)

    # --------------------------------------------------
    # DIMENSIONNEMENT DYNAMIQUE
    # --------------------------------------------------

    def _resize_render_target(self):
        if self._closed:
            return

        width = self.width()
        height = self.height()

        if width <= 1 or height <= 1:
            return

        new_size = (width, height)

        if new_size == self._render_size:
            self.refresh()
            return

        try:
            # Adapter réellement la résolution VTK
            self.pl.window_size = new_size

            self._render_size = new_size

            self.pl.render()
            self.refresh()

        except Exception as exc:
            print(f"[VTK RESIZE] {exc}")

    # --------------------------------------------------
    # RENDU
    # --------------------------------------------------

    def refresh(self):
        if self._closed:
            return

        if self.width() <= 0 or self.height() <= 0:
            return

        try:
            img = self.pl.screenshot(return_img=True)

            h, w, _ = img.shape

            qimg = QImage(
                img.data,
                w,
                h,
                img.strides[0],
                QImage.Format.Format_RGB888
            ).copy()

            pixmap = QPixmap.fromImage(qimg)

            self.setPixmap(
                pixmap.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        except Exception as exc:
            print(f"[VTK OFFSCREEN] {exc}")

    # --------------------------------------------------
    # CAMÉRA
    # --------------------------------------------------

    def reset_view(self):
        if self._closed:
            return

        self.pl.view_isometric()
        self.pl.reset_camera()
        self.pl.render()
        self.refresh()

    def rotate(self, degrees):
        if self._closed:
            return
        self.pl.camera.Azimuth(degrees)
        self.pl.render()
        self.refresh()

    def set_edges_visible(self, visible):
        if self._closed:
            return
        self._edges_visible = bool(visible)
        self._mesh_actor.GetProperty().SetEdgeVisibility(self._edges_visible)
        self.pl.render()
        self.refresh()

    # --------------------------------------------------
    # ROTATION
    # --------------------------------------------------

    def mousePressEvent(self, event):
        if event.button() in (
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.RightButton,
        ):
            self._last = event.position()
            self._drag_button = event.button()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._last is None or self._closed or self._drag_button is None:
            return

        delta = event.position() - self._last
        self._last = event.position()

        if self._drag_button == Qt.MouseButton.RightButton:
            _pan_camera(self.pl.camera, delta.x(), delta.y(), self.height())
        else:
            camera = self.pl.camera
            camera.Azimuth(-delta.x() * 0.5)
            camera.Elevation(delta.y() * 0.5)
            camera.OrthogonalizeViewUp()

        self.pl.render()
        self.refresh()
        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == self._drag_button:
            self._last = None
            self._drag_button = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    # --------------------------------------------------
    # ZOOM
    # --------------------------------------------------

    def wheelEvent(self, event):
        if self._closed:
            return

        delta = event.angleDelta().y()

        if delta == 0:
            return

        factor = 1.1 if delta > 0 else 1 / 1.1

        self.pl.camera.Zoom(factor)

        self.pl.render()
        self.refresh()

        event.accept()

    # --------------------------------------------------
    # REDIMENSIONNEMENT
    # --------------------------------------------------

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if not self._closed:
            self._resize_timer.start()

    # --------------------------------------------------
    # FERMETURE
    # --------------------------------------------------

    def closeEvent(self, event):
        self.close_renderer()
        super().closeEvent(event)

    def close_renderer(self):
        if self._closed:
            return

        self._closed = True

        self._resize_timer.stop()

        try:
            self.pl.close()
        except Exception:
            pass
class Inline3DViewer(QFrame):
    """Visualiseur STL avec rendu VTK hors écran."""

    open_requested = pyqtSignal(object)

    def __init__(
        self, model_data, parent=None, show_open_button=True,
        flexible_height=False,
    ):
        super().__init__(parent)

        self.model_data = dict(model_data or {})
        self.model_path = safe_path(
            self.model_data.get("path", "")
        )

        if not self.model_path.is_file():
            raise FileNotFoundError(
                f"Fichier STL introuvable : {self.model_path}"
            )

        self.setObjectName("inline3DViewer")
        if flexible_height:
            self.setMinimumHeight(0)
            self.setMaximumHeight(16777215)
        else:
            self.setMinimumHeight(600)
            self.setMaximumHeight(600)

        self.setStyleSheet("""
            QFrame#inline3DViewer {
                background:#050B12;
                border:1px solid #174052;
                border-radius:8px;
            }

            QLabel {
                color:#B9DCE5;
                background:transparent;
                border:none;
            }

            QPushButton {
                background:#102B38;
                color:#C8F5FF;
                border:1px solid #216078;
                border-radius:4px;
                padding:6px 12px;
                font-weight:600;
            }

            QPushButton:hover {
                background:#17485B;
            }

            QPushButton#rotationButton:checked,
            QPushButton#edgeButton:checked {
                background:#00AFCF;
                border-color:#7CEEFF;
                color:#102B38;
            }

            QPushButton#stlButton {
                background:#123D32;
                border-color:#27865F;
                color:#A5F0C7;
            }

            QPushButton#stlButton:hover {
                background:#195641;
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 9, 10, 9)
        root.setSpacing(7)

        # En-tête
        top = QHBoxLayout()

        title = QLabel(
            self.model_data.get("title", "Modèle 3D")
        )
        title.setStyleSheet(
            "font-size:13px;font-weight:700;color:#D9F8FF;"
        )

        top.addWidget(title, 1)

        self.status_label = QLabel("STL • mm")
        self.status_label.setStyleSheet(
            "font-size:11px;color:#70D9A6;"
        )
        top.addWidget(self.status_label)

        if show_open_button:
            # ouvrir en grand
            open_button = QPushButton()
            open_button.setIcon(QIcon("Icons/arrow-up-right-from-square-solid-full.svg"))
            open_button.setToolTip("Ouvrir en grand")
            open_button.setCursor(Qt.CursorShape.PointingHandCursor)
            open_button.clicked.connect(
                lambda: self.open_requested.emit(self.model_data)
            )
            top.addWidget(open_button)

        reset_button = QPushButton()
        reset_button.setIcon(QIcon("Icons/expand-solid-full.svg"))
        reset_button.setToolTip("Réinitialiser la vue")
        reset_button.setCursor(Qt.CursorShape.PointingHandCursor)
        reset_button.clicked.connect(self.reset_camera)
        top.addWidget(reset_button)

        self.rotation_button = QPushButton()
        self.rotation_button.setIcon(QIcon("Icons/arrows-spin-solid-full.svg"))
        self.rotation_button.setObjectName("rotationButton")
        self.rotation_button.setCheckable(True)
        self.rotation_button.setChecked(True)
        self.rotation_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rotation_button.setToolTip("Désactiver la rotation automatique")
        self.rotation_button.toggled.connect(self.set_auto_rotation)
        top.addWidget(self.rotation_button)

        self.edge_button = QPushButton()
        self.edge_button.setIcon(QIcon("Icons/eye-solid-full.svg"))
        self.edge_button.setObjectName("edgeButton")
        self.edge_button.setCheckable(True)
        self.edge_button.setChecked(True)
        self.edge_button.setToolTip("Masquer les arêtes du maillage")
        self.edge_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.edge_button.toggled.connect(self.set_edges_visible)
        top.addWidget(self.edge_button)

        export_button = QPushButton()
        export_button.setIcon(QIcon("Icons/download-solid-full.svg"))
        export_button.setToolTip("Enregistrer en STL")
        export_button.setCursor(Qt.CursorShape.PointingHandCursor)
        export_button.setObjectName("stlButton")
        export_button.clicked.connect(self.export_stl)
        top.addWidget(export_button)

        root.addLayout(top)

        # Zone 3D
        self.viewer_host = QWidget(self)
        # self.viewer_host.setMinimumHeight(480)
        self.viewer_host.setStyleSheet(
            "background:#050B12;"
            "border:1px solid #153746;"
            "border-radius:8px;"
        )

        self.viewer_layout = QVBoxLayout(self.viewer_host)
        self.viewer_layout.setContentsMargins(0, 0, 0, 0)
        self.viewer_layout.setSpacing(0)

        root.addWidget(self.viewer_host, 1)

        # Initialisation du moteur
        self._mesh = None
        self.view = None
        self.rotation_timer = QTimer(self)
        self.rotation_timer.setInterval(50)
        self.rotation_timer.timeout.connect(self._rotate_model)

        try:
            import pyvista as pv

            self._mesh = pv.read(str(self.model_path))

            if isinstance(self._mesh, pv.MultiBlock):
                self._mesh = self._mesh.combine()

            if (
                self._mesh.n_points == 0
                or self._mesh.n_cells == 0
            ):
                raise ValueError(
                    "Le STL ne contient aucune géométrie exploitable."
                )

            # Rendu hors écran
            self.view = OffscreenSTLView(
                self._mesh,
                self.viewer_host
            )

            self.viewer_layout.addWidget(self.view)

            self.status_label.setText("STL • Rendu actif")
            self.set_auto_rotation(self.rotation_button.isChecked())

        except Exception as exc:
            self.edge_button.setDisabled(True)
            self.rotation_button.setChecked(False)
            self.rotation_button.setDisabled(True)

            if self.view is not None:
                self.view.close_renderer()
                self.view = None


            fallback = QLabel(
                "Visualiseur 3D indisponible.\n\n"
                f"Détail : {exc}"
            )

            fallback.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )
            fallback.setWordWrap(True)

            self.viewer_layout.addWidget(fallback)

            self.status_label.setText(
                "STL généré • aperçu indisponible"
            )

    def set_auto_rotation(self, enabled):
        if enabled and self.view is not None:
            self.rotation_button.setToolTip("Désactiver la rotation automatique")
            self.rotation_timer.start()
        else:
            self.rotation_button.setToolTip("Activer la rotation automatique")
            self.rotation_timer.stop()

    def _rotate_model(self):
        if self.view is None:
            self.rotation_timer.stop()
            return
        try:
            self.view.rotate(0.5)
        except Exception as exc:
            self.status_label.setToolTip(str(exc))

    def reset_camera(self):
        if self.view is not None:
            try:
                self.view.reset_view()
            except Exception as exc:
                self.status_label.setToolTip(str(exc))

    def set_edges_visible(self, visible):
        self.edge_button.setToolTip(
            "Masquer les arêtes du maillage"
            if visible else "Afficher les arêtes du maillage"
        )
        if self.view is not None:
            try:
                self.view.set_edges_visible(visible)
            except Exception as exc:
                self.status_label.setToolTip(str(exc))

    def export_stl(self):
        destination, _ = QFileDialog.getSaveFileName(
            self,
            "Exporter le modèle STL",
            str(Path.home() / self.model_path.name),
            "Fichier STL (*.stl)"
        )

        if not destination:
            return

        target = Path(destination)

        if target.suffix.lower() != ".stl":
            target = target.with_suffix(".stl")

        try:
            import shutil

            shutil.copy2(self.model_path, target)

            self.status_label.setText(
                f"Exporté : {target.name}"
            )

        except Exception as exc:
            QMessageBox.warning(
                self,
                "Export STL impossible",
                str(exc)
            )

    def closeEvent(self, event):
        self.close_renderer()
        super().closeEvent(event)

    def close_renderer(self):
        self.rotation_timer.stop()
        if self.view is not None:
            self.view.close_renderer()
            self.view = None


class FunctionSurfaceViewer(QFrame):
    """Interactive PyVista renderer for a sampled z=f(x,y) surface."""

    open_requested = pyqtSignal(object)
    SURFACE_COLORS = tuple(
        "#{:02X}{:02X}{:02X}".format(
            round(0x08 + (0x27 - 0x08) * index / 255),
            round(0x7C + (0x86 - 0x7C) * index / 255),
            round(0x9A + (0x5F - 0x9A) * index / 255),
        )
        for index in range(256)
    )

    def __init__(
        self, surface_data, parent=None, show_open_button=True,
        flexible_height=False,
    ):
        super().__init__(parent)
        self.surface_data = dict(surface_data or {})
        self._closed = False
        self._last_position = None
        self._drag_button = None
        self._plotter = None
        self._image_view = None
        self._bounds = None
        self._grid_actor = None
        self._axes_widget = None
        self.setMinimumSize(0, 0 if flexible_height else 400)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet("""
            QFrame { background:#050B12; border:1px solid #174052; border-radius:8px; }
            QLabel { color:#B9DCE5; background:transparent; border:none; }
            QPushButton {
                background:#102B38; color:#C8F5FF; border:1px solid #216078;
                border-radius:4px; padding:6px 12px; font-weight:600;
            }
            QPushButton:hover { background:#17485B; }
            QPushButton#rotationButton:checked,
            QPushButton#edgeButton:checked {
                background:#00AFCF;
                border-color:#7CEEFF;
                color:#102B38;
            }
            QPushButton#stlButton {
                background:#123D32;
                border-color:#27865F;
                color:#A5F0C7;
            }
            QPushButton#stlButton:hover { background:#195641; }
        """)
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 9, 10, 9)
        root.setSpacing(7)
        toolbar = QHBoxLayout()
        title = QLabel(str(self.surface_data.get("title", "Surface 3D"))[:120])
        title.setStyleSheet("font-size:13px;font-weight:700;color:#D9F8FF;")
        toolbar.addWidget(title, 1)
        if show_open_button:
            open_button = QPushButton()
            open_button.setIcon(QIcon("Icons/arrow-up-right-from-square-solid-full.svg"))
            open_button.setToolTip("Ouvrir en grand")
            open_button.setCursor(Qt.CursorShape.PointingHandCursor)
            open_button.clicked.connect(lambda: self.open_requested.emit(self.surface_data))
            toolbar.addWidget(open_button)
        reset_button = QPushButton()
        reset_button.setIcon(QIcon("Icons/expand-solid-full.svg"))
        reset_button.setToolTip("Réinitialiser la vue")
        reset_button.setCursor(Qt.CursorShape.PointingHandCursor)
        reset_button.clicked.connect(self.reset_view)
        toolbar.addWidget(reset_button)

        self.rotation_button = QPushButton()
        self.rotation_button.setIcon(QIcon("Icons/arrows-spin-solid-full.svg"))
        self.rotation_button.setObjectName("rotationButton")
        self.rotation_button.setCheckable(True)
        self.rotation_button.setToolTip("Activer la rotation automatique")
        self.rotation_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rotation_button.toggled.connect(self.set_auto_rotation)
        toolbar.addWidget(self.rotation_button)

        self.axes_button = QPushButton()
        self.axes_button.setIcon(QIcon("Icons/eye-solid-full.svg"))
        self.axes_button.setObjectName("edgeButton")
        self.axes_button.setCheckable(True)
        self.axes_button.setChecked(True)
        self.axes_button.setToolTip("Masquer les axes et la grille")
        self.axes_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.axes_button.toggled.connect(self.set_axes_visible)
        toolbar.addWidget(self.axes_button)

        save_button = QPushButton()
        save_button.setIcon(QIcon("Icons/download-solid-full.svg"))
        save_button.setToolTip("Enregistrer en PNG")
        save_button.setObjectName("stlButton")
        save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        save_button.clicked.connect(self.save_png)
        toolbar.addWidget(save_button)
        root.addLayout(toolbar)

        self._image_view = _SurfaceImageView(self, self)
        self._image_view.setText("Initialisation de la surface 3D…")
        self._image_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._image_view.setMinimumSize(0, 0)
        self._image_view.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Ignored,
        )
        self._image_view.setStyleSheet("background:#050B12;border:none;")
        self._image_view.setMouseTracking(True)
        self._image_view.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        root.addWidget(self._image_view, 1)

        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.setInterval(60)
        self._resize_timer.timeout.connect(self._resize_render_target)
        self._rotation_timer = QTimer(self)
        self._rotation_timer.setInterval(50)
        self._rotation_timer.timeout.connect(self._rotate_surface)

        try:
            self._create_surface()
            QTimer.singleShot(0, self._resize_render_target)
        except ImportError as error:
            self._image_view.setText(
                "Visualisation 3D indisponible : PyVista est nécessaire.\n"
                "Installez la dépendance indiquée dans requirements.txt.\n\n"
                f"Détail : {error}"
            )
        except Exception as error:
            self.close_renderer()
            self._image_view.setText(f"Surface 3D invalide : {error}")

    def _create_surface(self):
        import numpy as np
        import pyvista as pv

        x_bounds = self.surface_data["x_range"]
        y_bounds = self.surface_data["y_range"]
        z_bounds = self.surface_data["z_range"]
        sample_count = self.surface_data.get(
            "resolution", SURFACE_RESOLUTION_DEFAULT
        )
        if (
            isinstance(sample_count, bool)
            or not isinstance(sample_count, int)
            or not 51 <= sample_count <= 301
        ):
            raise ValueError("La résolution de la surface doit être comprise entre 51 et 301.")
        xs = [
            float(x_bounds[0]) + (float(x_bounds[1]) - float(x_bounds[0])) * index / (sample_count - 1)
            for index in range(sample_count)
        ]
        ys = [
            float(y_bounds[0]) + (float(y_bounds[1]) - float(y_bounds[0])) * index / (sample_count - 1)
            for index in range(sample_count)
        ]
        function = compile_plot_expression(self.surface_data["expression"], ("x", "y"))

        points = []
        z_scalars = []
        for y_value in ys:
            for x_value in xs:
                try:
                    z_value = function(x=x_value, y=y_value)
                except ValueError:
                    z_value = None
                points.append((x_value, y_value, z_value if z_value is not None else 0.0))
                z_scalars.append(z_value if z_value is not None else np.nan)

        faces = []
        for j in range(len(ys) - 1):
            for i in range(len(xs) - 1):
                quad = (j * len(xs) + i, j * len(xs) + i + 1,
                        (j + 1) * len(xs) + i + 1, (j + 1) * len(xs) + i)
                if all(math.isfinite(z_scalars[index]) for index in quad):
                    faces.extend((4, *quad))
        if not faces:
            raise ValueError("La fonction ne produit aucune cellule de surface définie.")

        mesh = pv.PolyData(np.asarray(points), np.asarray(faces, dtype=np.int64))
        mesh.point_data["z"] = np.asarray(z_scalars)
        bounds = (
            float(x_bounds[0]), float(x_bounds[1]),
            float(y_bounds[0]), float(y_bounds[1]),
            float(z_bounds[0]), float(z_bounds[1]),
        )
        self._bounds = bounds
        mesh = mesh.clip_box(bounds=bounds, invert=False)
        if mesh.n_cells == 0:
            raise ValueError("Aucune portion de la surface n'est comprise dans les plages d'axes.")

        self._plotter = pv.Plotter(off_screen=True, window_size=(900, 600))
        self._plotter.set_background("#050B12")
        self._plotter.add_mesh(
            mesh, scalars="z", cmap=list(self.SURFACE_COLORS), show_scalar_bar=False,
            smooth_shading=True, clim=bounds[4:6], n_colors=256,
            ambient=0.35, diffuse=0.65,
        )
        self._grid_actor = self._plotter.show_grid(
            bounds=bounds, xtitle="X", ytitle="Y", ztitle="Z",
            color="#52717A", font_size=9,
        )
        self._axes_widget = self._plotter.add_axes(line_width=1, color="#9BC8D1")
        if bounds[0] <= 0 <= bounds[1] and bounds[2] <= 0 <= bounds[3]:
            self._plotter.add_mesh(
                pv.Line((bounds[0], 0, 0), (bounds[1], 0, 0)),
                color="#426674", line_width=1, opacity=0.65,
            )
            self._plotter.add_mesh(
                pv.Line((0, bounds[2], 0), (0, bounds[3], 0)),
                color="#426674", line_width=1, opacity=0.65,
            )
        if bounds[4] <= 0 <= bounds[5]:
            self._plotter.add_mesh(
                pv.Line((0, 0, bounds[4]), (0, 0, bounds[5])),
                color="#426674", line_width=1, opacity=0.65,
            )
        self._plotter.view_isometric()
        self._plotter.reset_camera(bounds=self._bounds)

    def _resize_render_target(self):
        if self._closed or self._plotter is None or self._image_view is None:
            return
        width, height = self._image_view.width(), self._image_view.height()
        if width <= 1 or height <= 1:
            return
        try:
            if tuple(self._plotter.window_size) != (width, height):
                self._plotter.window_size = (width, height)
                self._plotter.render()
            self.refresh()
        except Exception as error:
            self._image_view.setText(f"Redimensionnement 3D impossible : {error}")

    def refresh(self):
        if self._closed or self._plotter is None or self._image_view is None:
            return
        try:
            image = self._plotter.screenshot(return_img=True)
            height, width, _channels = image.shape
            qimage = QImage(
                image.data, width, height, image.strides[0],
                QImage.Format.Format_RGB888,
            ).copy()
            self._image_view.setPixmap(QPixmap.fromImage(qimage).scaled(
                self._image_view.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        except Exception as error:
            self._image_view.setText(f"Rendu 3D impossible : {error}")

    def reset_view(self):
        if self._plotter is None or self._closed:
            return
        self._plotter.view_isometric()
        self._plotter.reset_camera(bounds=self._bounds)
        self.refresh()

    def set_auto_rotation(self, enabled):
        self.rotation_button.setToolTip(
            "Désactiver la rotation automatique"
            if enabled else "Activer la rotation automatique"
        )
        if enabled:
            self._rotation_timer.start()
        else:
            self._rotation_timer.stop()

    def _rotate_surface(self):
        if self._plotter is None or self._closed:
            self._rotation_timer.stop()
            return
        self._plotter.camera.Azimuth(0.5)
        self._plotter.render()
        self.refresh()

    def set_axes_visible(self, visible):
        self.axes_button.setToolTip(
            "Masquer les axes et la grille"
            if visible else "Afficher les axes et la grille"
        )
        for actor in (self._grid_actor, self._axes_widget):
            if actor is not None:
                if hasattr(actor, "SetEnabled"):
                    actor.SetEnabled(bool(visible))
                else:
                    actor.SetVisibility(bool(visible))
        if self._plotter is not None and not self._closed:
            self._plotter.render()
            self.refresh()

    def save_png(self):
        if self._plotter is None or self._closed:
            QMessageBox.warning(self, "Enregistrement impossible", "La surface 3D n'est pas disponible.")
            return
        title = "".join(
            "_" if character in '<>:"/\\|?*' else character
            for character in str(self.surface_data.get("title", "surface_3d"))
        ).strip(" .")
        destination, _ = QFileDialog.getSaveFileName(
            self, "Enregistrer la surface 3D", f"{title or 'surface_3d'}.png",
            "Image PNG (*.png)",
        )
        if not destination:
            return
        target = Path(destination)
        if target.suffix.lower() != ".png":
            target = target.with_suffix(".png")
        try:
            self._plotter.screenshot(str(target), window_size=(1200, 900))
        except Exception as error:
            QMessageBox.warning(self, "Enregistrement impossible", str(error))

    def _mouse_press(self, event):
        if event.button() in (
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.RightButton,
        ):
            self._last_position = event.position()
            self._drag_button = event.button()
            self._image_view.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()

    def _mouse_move(self, event):
        if (
            self._last_position is None
            or self._drag_button is None
            or self._plotter is None
            or self._closed
        ):
            return
        delta = event.position() - self._last_position
        self._last_position = event.position()
        if self._drag_button == Qt.MouseButton.RightButton:
            _pan_camera(
                self._plotter.camera,
                delta.x(),
                delta.y(),
                self._image_view.height(),
            )
        else:
            camera = self._plotter.camera
            camera.Azimuth(-delta.x() * 0.5)
            camera.Elevation(delta.y() * 0.5)
            camera.OrthogonalizeViewUp()
        self._plotter.render()
        self.refresh()
        event.accept()

    def _mouse_release(self, event):
        if event.button() == self._drag_button:
            self._last_position = None
            self._drag_button = None
            self._image_view.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()

    def _wheel(self, event):
        if self._plotter is None or self._closed:
            return
        delta = event.angleDelta().y()
        if delta:
            self._plotter.camera.Zoom(1.1 if delta > 0 else 1 / 1.1)
            self._plotter.render()
            self.refresh()
        event.accept()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._image_view is not None and hasattr(self, "_resize_timer"):
            self._resize_timer.start()

    def close_renderer(self):
        if self._closed:
            return
        self._closed = True
        if hasattr(self, "_resize_timer"):
            self._resize_timer.stop()
        if hasattr(self, "_rotation_timer"):
            self._rotation_timer.stop()
        if self._plotter is not None:
            try:
                self._plotter.close()
            except Exception:
                pass
            self._plotter = None

    def closeEvent(self, event):
        self.close_renderer()
        super().closeEvent(event)


class _SurfaceImageView(QLabel):
    def __init__(self, viewer, parent=None):
        super().__init__(parent)
        self.viewer = viewer

    def mousePressEvent(self, event):
        self.viewer._mouse_press(event)

    def mouseMoveEvent(self, event):
        self.viewer._mouse_move(event)

    def mouseReleaseEvent(self, event):
        self.viewer._mouse_release(event)

    def wheelEvent(self, event):
        self.viewer._wheel(event)
