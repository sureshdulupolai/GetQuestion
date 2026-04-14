import pypdf

def dump_pdf(filename, output_txt):
    try:
        reader = pypdf.PdfReader(filename)
        with open(output_txt, "w", encoding="utf-8") as f:
            for i, page in enumerate(reader.pages):
                f.write(f"--- Page {i+1} ---\n")
                f.write(page.extract_text())
                f.write("\n\n")
        print(f"Dumped {filename} to {output_txt}")
    except Exception as e:
        print(f"Error reading {filename}: {e}")

dump_pdf("software quality assurance.pdf", "scratch/sqa_dump.txt")
dump_pdf("SOFTWARE TESTING .pdf", "scratch/st_dump.txt")
