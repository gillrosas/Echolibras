from PyPDF2 import PdfReader

def extrair_texto_pdf(arquivo_pdf):
        texto = ""
        try:
            leitor_pdf = PdfReader(arquivo_pdf)
            for pagina_num in range(len(leitor_pdf.pages)):
                pagina = leitor_pdf.pages[pagina_num]
                texto += pagina.extract_text() + "\n"
        except Exception as e:
            return f"Ocorreu um erro ao ler o PDF: {e}"
        return texto