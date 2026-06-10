import sys
import subprocess

# --- BLOQUE DE AUTO-INSTALACIÓN CORREGIDO ---
try:
    import wikipediaapi
    import reportlab
    import requests
except ModuleNotFoundError:
    print("📦 Librerías faltantes detectadas.")
    print("Instalando 'wikipedia-api', 'reportlab' y 'requests'...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "wikipedia-api", "reportlab", "requests"])
        print("✅ Instalación completada con éxito. Ejecuta el script de nuevo.\n" + "="*50)
    except Exception as e:
        print(f"❌ Error al intentar instalar automáticamente: {e}")
        print("Prueba abriendo tu terminal y ejecutando de forma manual:")
        print(f"{sys.executable} -m pip install wikipedia-api reportlab requests")
    sys.exit()
# --------------------------------------------

import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def obtener_informacion_wikipedia(tema, codigo_idioma):
    """
    Busca un tema en Wikipedia y devuelve el resumen, contenido y la URL de una imagen si existe.
    """
    user_agent = "CodeInPlaceProject/1.0 (contact: estudiante@stanford.edu)"
    wiki = wikipediaapi.Wikipedia(user_agent=user_agent, language=codigo_idioma)
    
    pagina = wiki.page(tema)
    
    if not pagina.exists():
        return None, None, None
    
    resumen = pagina.summary
    contenido_completo = pagina.text[:2000].replace('\n', '<br/>') + "..."  
    
    # Intentar obtener la primera imagen disponible en la página
    url_imagen = None
    if pagina.images:
        # Obtenemos la lista de imágenes y filtramos extensiones comunes útiles para reportlab
        for img_nombre, img_obj in pagina.images.items():
            if img_obj.url.lower().endswith(('.jpg', '.jpeg', '.png')):
                url_imagen = img_obj.url
                break # Nos quedamos con la primera válida
    
    return resumen, contenido_completo, url_imagen

def descargar_imagen_temporal(url_imagen):
    """
    Descarga la imagen de forma temporal para que ReportLab pueda procesarla.
    """
    if not url_imagen:
        return None
    try:
        nombre_temporal = "temp_wiki_img.jpg"
        headers = {"User-Agent": "CodeInPlaceProject/1.0 (contact: estudiante@stanford.edu)"}
        respuesta = requests.get(url_imagen, headers=headers, timeout=10)
        if respuesta.status_code == 200:
            with open(nombre_temporal, "wb") as f:
                f.write(respuesta.content)
            return nombre_temporal
    except Exception as e:
        print(f"⚠️ No se pudo descargar la imagen: {e}")
    return None

def generar_reporte_pdf(tema, resumen, contenido, url_imagen, nombre_archivo, idioma_elegido):
    """
    Crea un documento PDF estructurado adaptando los títulos e insertando una imagen si está disponible.
    """
    doc = SimpleDocTemplate(nombre_archivo, pagesize=letter,
                            rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    story = []
    
    estilos = getSampleStyleSheet()
    
    estilo_titulo = ParagraphStyle(
        'TituloProyecto', parent=estilos['Title'],
        fontName='Helvetica-Bold', fontSize=24, leading=28, spaceAfter=20
    )
    
    estilo_subtitulo = ParagraphStyle(
        'SubtituloProyecto', parent=estilos['Heading2'],
        fontName='Helvetica-Bold', fontSize=14, leading=18, spaceBefore=12, spaceAfter=6
    )
    
    estilo_cuerpo = ParagraphStyle(
        'CuerpoProyecto', parent=estilos['BodyText'],
        fontName='Helvetica', fontSize=11, leading=16, spaceAfter=10
    )

    textos_interfaz = {
        "es": {"titulo": "Reporte de Investigación", "sub1": "Resumen Ejecutivo", "sub2": "Información Detallada"},
        "en": {"titulo": "Research Report", "sub1": "Executive Summary", "sub2": "Detailed Information"},
        "fr": {"titulo": "Rapport de Recherche", "sub1": "Résumé Exécutif", "sub2": "Informations Détaillées"},
        "de": {"titulo": "Forschungsbericht", "sub1": "Frühe Zusammenfassung", "sub2": "Detaillierte Informationen"},
        "pt": {"titulo": "Relatório de Pesquisa", "sub1": "Resumo Executivo", "sub2": "Informações Detalhadas"}
    }
    
    etiquetas = textos_interfaz.get(idioma_elegido, textos_interfaz["en"])

    # Encabezado principal
    story.append(Paragraph(f"{etiquetas['titulo']}: {tema.title()}", estilo_titulo))
    story.append(Spacer(1, 12))
    
    # Insertar Imagen si existe y se pudo descargar
    archivo_imagen = descargar_imagen_temporal(url_imagen)
    if archivo_imagen and os.path.exists(archivo_imagen):
        try:
            # Insertamos la imagen controlando sus proporciones máximas (ej: 250px de ancho)
            img = Image(archivo_imagen, width=250, height=180)
            img.hAlign = 'CENTER'
            story.append(img)
            story.append(Spacer(1, 15))
        except Exception as e:
            print(f"⚠️ Error al renderizar la imagen en el PDF: {e}")
    
    # Secciones de Texto
    story.append(Paragraph(etiquetas['sub1'], estilo_subtitulo))
    story.append(Paragraph(resumen, estilo_cuerpo))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph(etiquetas['sub2'], estilo_subtitulo))
    story.append(Paragraph(contenido, estilo_cuerpo))
    
    doc.build(story)
    
    # Limpieza del archivo temporal de imagen si se creó
    if archivo_imagen and os.path.exists(archivo_imagen):
        os.remove(archivo_imagen)
        
    print(f"\n✅ ¡Éxito! El archivo PDF se ha guardado como '{nombre_archivo}'.")

def main():
    print("******************************************************")
    print(" GENERADOR DE RESUMEN PARA ESTUDIO MULTILINGÜE (PDF)  ")
    print("====================================================\n")
    
    print("Selecciona el idioma para tu reporte:")
    print("1. Español (es)")
    print("2. English (en)")
    print("3. Français (fr)")
    print("4. Deutsch (de)")
    print("5. Português (pt)")
    
    opcion = input("Introduce el número de tu opción (1-5): ").strip()
    
    mapa_idiomas = {"1": "es", "2": "en", "3": "fr", "4": "de", "5": "pt"}
    codigo_idioma = mapa_idiomas.get(opcion, "es")  
    
    print(f"-> Idioma seleccionado: {codigo_idioma.upper()}\n")

    tema_busqueda = input("Introduce el tema o concepto que deseas resumir: ").strip()
    
    if not tema_busqueda:
        print("❌ Error: No introdujiste ningún término de búsqueda.")
        return

    print(f"\n🔍 Buscando '{tema_busqueda}' en Wikipedia ({codigo_idioma.upper()})...")
    resumen, contenido, url_imagen = obtener_informacion_wikipedia(tema_busqueda, codigo_idioma)
    
    if resumen is None:
        print(f"❌ Error: No se encontró información sobre '{tema_busqueda}' en ese idioma.")
        print("Intenta con un término más general o verifica la ortografía.")
        return
        
    print("📝 Información encontrada. Generando el documento...")
    
    archivo_salida = f"Reporte_{codigo_idioma}_{tema_busqueda.replace(' ', '_')}.pdf"
    
    generar_reporte_pdf(tema_busqueda, resumen, contenido, url_imagen, archivo_salida, codigo_idioma)

if __name__ == "__main__":
    main()
