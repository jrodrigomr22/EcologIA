# 🌿 EcologIA

Asistente educativo de IA para identificar de forma preliminar flora y fauna de México y explicar temas de vida marina, especies extintas, vida prehistórica y biomas.

Proyecto de la materia Minería de Datos. Construido con la API de OpenAI y Streamlit.

## Funcionalidades
- Chat para describir un organismo observado o hacer preguntas generales.
- Hasta 3 especies posibles con nivel de confianza (alto, medio, bajo).
- Avisos de peligro, conservación y fuentes con enlaces.
- Rechazo de consultas fuera de alcance y límites de seguridad (no confirma comestibilidad, deriva emergencias al 911).
- Tres diseños visuales: Bosque, Océano y Subterráneo.
- Historial de conversaciones durante la sesión.

## Requisitos
- Python 3.10 o superior
- Cuenta de OpenAI con clave de API y saldo
- Dependencias en `requirements.txt`: `streamlit`, `openai>=2.0`

## Instalación y ejecución
1. Clonar el repositorio o abrirlo en GitHub Codespaces.
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Copiar `.streamlit/secrets.toml.example` como `.streamlit/secrets.toml` y escribir la clave:
   ```toml
   OPENAI_API_KEY = "tu-clave"
   ```
   Este archivo está en `.gitignore` y no se sube al repositorio.
4. Ejecutar:
   ```bash
   streamlit run streamlit_app.py
   ```

## Configuración del modelo
| Parámetro | Valor |
|---|---|
| Modelo | `gpt-4.1-mini` |
| API | Responses API con herramienta `web_search` |
| temperature | 0.3 |
| max_output_tokens | 900 |

Costo aproximado: 0.015–0.04 USD por pregunta, según el número de búsquedas web.

## Estructura del proyecto
```
streamlit_app.py              # aplicación (prompt, diseños, chat y manejo de errores)
requirements.txt              # dependencias
.streamlit/secrets.toml.example  # plantilla de la clave (sin datos reales)
.gitignore                    # excluye .streamlit/secrets.toml
```

## Limitaciones conocidas
- La identificación es preliminar y puede confundir especies parecidas; debe confirmarse con un experto.
- Solo trabaja con texto, no con fotografías.
- La búsqueda web no está restringida a dominios: el filtro se retiró por incompatibilidad con `gpt-4.1-mini`. Las fuentes recomendadas se priorizan desde el prompt.
- Las conversaciones se pierden al recargar la página.
- Requiere internet, una clave válida y saldo en la API.

## Uso responsable
Las respuestas pueden contener errores. EcologIA no sustituye a un experto, médico o guía local. No compartas datos personales.