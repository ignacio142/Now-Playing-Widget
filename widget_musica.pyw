import sys
import asyncio
import io
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame
from PyQt6.QtCore import Qt, QTimer, QPoint, QSize, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap, QFont, QIcon, QImage

# ¡Estas son las líneas clave que faltaban para hablar con Windows!
from winsdk.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as MediaManager
from winsdk.windows.storage.streams import DataReader

class BuscadorMusica(QThread):
    # Señales para enviar datos de vuelta a la interfaz
    datos_actualizados = pyqtSignal(str, str, object)

    def __init__(self, controlador):
        super().__init__()
        self.controlador = controlador
        self._corriendo = True

    def run(self):
        # Corre en un hilo separado
        while self._corriendo:
            try:
                # Usamos asyncio nuevo por cada iteración para evitar cruces
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                titulo, artista, imagen_bytes = loop.run_until_complete(self.controlador.obtener_datos_actuales())
                loop.close()
                
                # Emitimos la señal con los datos encontrados
                self.datos_actualizados.emit(titulo, artista, imagen_bytes)
            except Exception as e:
                print(f"Error en el hilo: {e}")
            
            # Pausa manual de 2 segundos
            self.msleep(2000)

    def stop(self):
        self._corriendo = False

class ControladorMedios:
    def __init__(self):
        self.titulo = ""
        self.artista = ""
        self.album_art = None # Guardará la imagen cruda (bytes)
        self.manager = None
        self.session = None

    async def init_session(self):
        try:
            self.manager = await MediaManager.request_async()
            self.session = self.manager.get_current_session()
        except Exception:
            pass

    async def obtener_datos_actuales(self):
        await self.init_session()
        if not self.session:
            return "Nada sonando...", "Esperando...", None

        try:
            info = await self.session.try_get_media_properties_async()
            titulo = info.title if info.title else "Desconocido"
            artista = info.artist if info.artist else "Desconocido"
            
            # --- LÓGICA PARA EXTRAER LA IMAGEN ---
            imagen_bytes = None
            if info.thumbnail:
                stream_ref = info.thumbnail
                # Abre un flujo de lectura para la imagen
                stream = await stream_ref.open_read_async()
                if stream:
                    # Lee los bytes del flujo
                    reader = DataReader(stream)
                    await reader.load_async(stream.size)
                    buffer = reader.read_buffer(stream.size)
                    # Convierte el buffer de Windows a bytes de Python
                    imagen_bytes = bytes(buffer)
            
            return titulo, artista, imagen_bytes

        except Exception as e:
            print(f"Error leyendo info: {e}")
            return "Buscando...", "", None

class WidgetMusical(QWidget):
    def __init__(self):
        super().__init__()
        
        self.controlador = ControladorMedios()
        self.old_pos = self.pos()
        
        # 1. Configuración de la Ventana (Sin bordes, pegado al fondo del escritorio)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnBottomHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Tamaño fijo para parecerse al diseño de Dua Lipa
        self.setFixedSize(450, 180)

        # 2. Estructura principal (El contenedor con bordes redondeados y fondo semi-transparente)
        self.container = QFrame(self)
        self.container.setGeometry(0, 0, self.width(), self.height())
        # Aquí definimos el diseño exacto: color oscuro, bordes MUY redondeados
        self.container.setStyleSheet("""
            QFrame {
                background-color: rgba(30, 25, 25, 230); /* Fondo oscuro cálido semi-transparente */
                border-radius: 25px; /* Bordes muy redondeados */
            }
        """)

        # 3. Layout principal horizontal (Imagen a la izq, texto a la der)
        layout_principal = QHBoxLayout(self.container)
        layout_principal.setContentsMargins(20, 20, 20, 20) # Margen interior
        layout_principal.setSpacing(20)

        # --- SECCIÓN IZQUIERDA: CARÁTULA DEL ÁLBUM ---
        self.label_imagen = QLabel()
        self.label_imagen.setFixedSize(140, 140)
        # Estilo para que la imagen también tenga bordes redondeados
        self.label_imagen.setStyleSheet("""
            QLabel {
                background-color: #2c2c2c;
                border-radius: 15px;
            }
        """)
        self.label_imagen.setScaledContents(True)
        # Cargamos una imagen "vacía" por defecto (podría ser un logo)
        self.set_default_image()
        
        layout_principal.addWidget(self.label_imagen)

        # --- SECCIÓN DERECHA: TEXTOS ---
        layout_textos = QVBoxLayout()
        layout_textos.setContentsMargins(0, 10, 0, 10)
        layout_textos.setSpacing(5)

        # Texto "NOW PLAYING" (Pequeño, gris claro, mayúsculas)
        self.label_now_playing = QLabel("NOW PLAYING")
        self.label_now_playing.setStyleSheet("color: #b0a8a8; font-size: 11px; font-weight: bold; letter-spacing: 2px;")
        self.label_now_playing.setFont(QFont("Segoe UI", 8))
        layout_textos.addWidget(self.label_now_playing)

        # Texto "Título de la canción" (Grande, blanco, negrita)
        self.label_titulo = QLabel("Esperando música...")
        self.label_titulo.setStyleSheet("color: white; font-size: 22px; font-weight: 800;")
        self.label_titulo.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.label_titulo.setWordWrap(True) # Si es muy largo, que baje de línea
        layout_textos.addWidget(self.label_titulo)

        # Texto "Artista" (Mediano, gris claro)
        self.label_artista = QLabel("Abre Spotify o YouTube")
        self.label_artista.setStyleSheet("color: #cfcaca; font-size: 16px;")
        self.label_artista.setFont(QFont("Segoe UI", 12))
        layout_textos.addWidget(self.label_artista)
        
        # Empujar todo hacia arriba para que quede alineado
        layout_textos.addStretch()

        layout_principal.addLayout(layout_textos)
        
        # Icono de nota musical arriba a la derecha (Simulado con texto por ahora)
        self.label_icono = QLabel("🎵")
        self.label_icono.setStyleSheet("color: white; font-size: 20px; background: transparent;")
        self.label_icono.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)
        # Añadimos el icono suelto en la ventana
        layout_principal.addWidget(self.label_icono, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)

        # En lugar de usar un QTimer que bloquea, usamos nuestro QThread
        self.hilo_buscador = BuscadorMusica(self.controlador)
        self.hilo_buscador.datos_actualizados.connect(self.actualizar_ui_con_datos)
        self.hilo_buscador.start()

    def set_default_image(self):
        # Crea una imagen sólida gris oscuro si no hay portada
        pixmap = QPixmap(140, 140)
        pixmap.fill(Qt.GlobalColor.darkGray)
        self.label_imagen.setPixmap(pixmap)

    def actualizar_ui_con_datos(self, titulo, artista, imagen_bytes):
        # Solo actualizar si el texto cambió (para no parpadear)
        if self.label_titulo.text() != titulo:
            # Acortar textos muy largos
            t = titulo[:35] + "..." if len(titulo) > 35 else titulo
            a = artista[:40] + "..." if len(artista) > 40 else artista
            
            self.label_titulo.setText(t)
            self.label_artista.setText(a)

            # Actualizar la imagen
            if imagen_bytes:
                # Convertimos los bytes crudos a un QImage y luego a QPixmap
                qimg = QImage.fromData(imagen_bytes)
                if not qimg.isNull():
                    pixmap = QPixmap.fromImage(qimg)
                    
                    # --- MAGIA PARA RECORTAR LA IMAGEN CON BORDES REDONDEADOS ---
                    # PyQt no redondea imágenes automáticamente, hay que dibujarla
                    target = QPixmap(140, 140)
                    target.fill(Qt.GlobalColor.transparent)
                    
                    import PyQt6.QtGui as QtGui
                    import PyQt6.QtCore as QtCore
                    painter = QtGui.QPainter(target)
                    painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
                    
                    path = QtGui.QPainterPath()
                    path.addRoundedRect(0, 0, 140, 140, 15, 15)
                    painter.setClipPath(path)
                    
                    # Dibujar la imagen escalada para rellenar
                    painter.drawPixmap(0, 0, pixmap.scaled(140, 140, QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding, QtCore.Qt.TransformationMode.SmoothTransformation))
                    painter.end()
                    
                    self.label_imagen.setPixmap(target)
            else:
                self.set_default_image()

    # --- EVENTOS PARA ARRASTRAR LA VENTANA ---
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        # Cambiamos "if not self.old_pos:" por esta línea para que VS Code sea feliz:
        if self.old_pos is None:
            return
        delta = event.globalPosition().toPoint() - self.old_pos
        self.move(self.pos() + delta)
        self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None

    def mouseDoubleClickEvent(self, event):
        # Doble clic cierra la app
        QApplication.quit()

# --- INICIO DEL PROGRAMA ---
if __name__ == '__main__':
    # Necesario para aplicaciones en PyQt
    app = QApplication(sys.argv)
    widget = WidgetMusical()
    widget.show()
    sys.exit(app.exec())