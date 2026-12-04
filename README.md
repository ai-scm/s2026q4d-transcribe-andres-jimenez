# s2026q4d-transcribe-andres-jimenez
This repo contains the assignment of Whisper transcription usage.

## Ejecución con Docker

No es necesario instalar Python, Whisper, FFmpeg ni las dependencias del proyecto en el sistema anfitrión. Únicamente se requiere tener Docker y Docker Compose instalados.

1. Clonar el repositorio:

   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd <DIRECTORIO_DEL_PROYECTO>
   ```

2. Crear el archivo `.env` con las variables de configuración del proyecto.

3. Construir e iniciar el contenedor:

   ```bash
   docker compose up -d --build
   ```

4. Colocar los archivos de audio o video en el directorio `media`.

5. Ejecutar la transcripción indicando el archivo de entrada:

   ```bash
   docker compose exec transcriptor transcribir /media/Audio_Corto.mp3
   ```

   Los formatos admitidos son MP3 y MP4. El resultado se genera en formato SubViewer (`.sub`) dentro del directorio `media`.

**Nota:** La primera ejecución requiere conexión a Internet para descargar la imagen de Docker y el modelo de transcripción. Posteriormente, el modelo se reutiliza desde la caché local.

## Instalación y uso local (opcional)

El proyecto utiliza **uv** para la gestión de dependencias y **Docker** para facilitar su ejecución.

### Instalación de dependencias con uv

1. **Instalar uv:** si todavía no está instalado, ejecutar:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Clonar el repositorio y acceder al proyecto:**

   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd <DIRECTORIO_DEL_PROYECTO>
   ```

3. **Sincronizar las dependencias:**

   ```bash
   uv sync
   ```

   Este comando crea automáticamente un entorno virtual (`.venv`), instala las dependencias declaradas en `pyproject.toml` y utiliza `uv.lock` para mantener versiones consistentes.

4. **Activar el entorno virtual (opcional):**

    Este paso es opcional, pues si únicamente se ejecuta el contenedor (como se especificó, no hace falta )

   En Linux:

   ```bash
   source .venv/bin/activate
   ```

   En Windows:

   ```powershell
   .venv\Scripts\activate
   ```

5. **Verificar la instalación:**

   ```bash
   uv run transcribir --help
   ```

   Esto permite comprobar que la aplicación y su comando de ejecución están disponibles.

### Instalación del proyecto

1. Clonar el repositorio.
2. Crear el archivo `.env` a partir de las variables de configuración requeridas.
3. Instalar las dependencias con `uv sync`.
4. Construir e iniciar el contenedor:

   ```bash
   docker compose up -d --build
   ```

5. Ejecutar una transcripción indicando la ruta del archivo de audio:

   ```bash
   docker compose exec transcriptor transcribir /media/Audio_Corto.mp3
   ```

   Los archivos de entrada deben ubicarse en el directorio `media`, que está montado como volumen en el contenedor. Se admiten archivos MP3 y MP4. El resultado se genera en formato SubViewer (`.sub`). Este directorio, toma de referencia el local para realizar su persistencia, de esta forma, al cargar algo en el directorio local, se actualiza el volumen del contenedor, y al escribir en el contenedor, se guarda en el local.

## Justificación del modelo y backend seleccionado

Se seleccionó Faster-Whisper con el modelo Small, utilizando CPU y el tipo de cómputo `int8`.

Faster-Whisper utiliza CTranslate2 como backend de inferencia, ofreciendo una ejecución optimizada y un menor consumo de recursos frente a la implementación original de Whisper basada en PyTorch.

El modelo Small representa un equilibrio entre precisión y consumo de recursos. Su ejecución mediante CPU con cuantización `int8` permite adaptarse a las capacidades del equipo disponible, sin depender de una GPU compatible con CUDA.

## Control del consumo de memoria

Para evitar cargar archivos de audio completos en memoria, se utiliza FFmpeg para detectar silencios y dividir el audio en fragmentos de aproximadamente 60 segundos.

Cada fragmento se extrae como un archivo WAV temporal, con audio mono y frecuencia de muestreo de 16 kHz. Posteriormente, se procesa individualmente mediante Faster-Whisper y sus segmentos de transcripción se incorporan progresivamente al archivo de subtítulos.

Los fragmentos se almacenan temporalmente en disco y se eliminan al finalizar el procesamiento. De esta manera, se evita mantener el audio completo en memoria y se limita el procesamiento a un fragmento por vez. Además, se utiliza cuantización `int8` para reducir el consumo de memoria del modelo.