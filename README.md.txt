Now Playing Widget for Windows 11

Un widget de escritorio moderno, estético y minimalista para Windows que muestra la canción que estás escuchando en tiempo real.

Inspirado en interfaces modernas, este widget se integra perfectamente en tu fondo de pantalla (estilo "Always on Bottom") para que puedas ver el título del artista y la carátula del álbum sin bloquear tus ventanas.

✨ Características

Detección Automática: Funciona con Spotify, YouTube (en Chrome/Edge), y la mayoría de reproductores multimedia de Windows.

Diseño Minimalista: Estilo "Now Playing", esquinas redondeadas y fondo translúcido.

Ligero: Desarrollado en Python con PyQt6, optimizado para no consumir recursos innecesarios.

Modo Fondo: Se mantiene pegado al escritorio para no estorbar tu flujo de trabajo.

🚀 Instalación (Paso a Paso)

Sigue estos pasos para ponerlo en marcha en tu PC:

1. Requisitos previos

Tener Python instalado (se recomienda versión 3.10 o superior). Puedes descargarlo desde la Microsoft Store.

Tener Windows 10 o 11.

2. Preparación

Clona este repositorio o descarga el archivo widget_musica.py en una carpeta de tu elección.

3. Instalación de dependencias

Abre una terminal (CMD o PowerShell) dentro de la carpeta del proyecto y ejecuta el siguiente comando para instalar las librerías necesarias:

pip install PyQt6 winsdk


🛠 Cómo usarlo

Ejecutar: Simplemente haz doble clic en widget_musica.py o ejecuta el siguiente comando en la terminal:

python widget_musica.py


Truco Pro: Si cambias la extensión del archivo de .py a .pyw, el widget se ejecutará en modo silencioso (sin abrir la consola negra de Windows).

Cerrar: Para cerrar el widget, simplemente haz doble clic rápido sobre él.

⚠️ Notas de desarrollo

VS Code: Si ves subrayados rojos en el código al abrirlo en VS Code, no te preocupes. Son errores falsos de lectura de la librería winsdk. El código funciona perfectamente al ejecutarlo.

Compatibilidad: Este script utiliza librerías nativas de Windows (winsdk), por lo que no funcionará en macOS o Linux.

Hecho con dedicación para personalizar el setup al máximo.


### ¿Qué te parece? 
Es claro, explica los requisitos y, sobre todo, menciona el truco de la `.pyw` que descubrimos juntos. 

**¿Ya tienes tu cuenta de GitHub lista para subir esto o necesitas ayuda con el comando para hacer el "commit" y subirlo?** ¡Ya tienes todo listo para mostrar tu trabajo al mundo!
