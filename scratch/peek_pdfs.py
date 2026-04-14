import pypdf

def peek_pdf(filename):
    print(f"--- {filename} ---")
    try:
        reader = pypdf.PdfReader(filename)
        for i in range(min(5, len(reader.pages))):
            print(f"Page {i+1}:")
            print(reader.pages[i].extract_text())
            print("-" * 20)
    except Exception as e:
        print(f"Error reading {filename}: {e}")

peek_pdf("SOFTWARE TESTING .pdf")
peek_pdf("software quality assurance.pdf")
