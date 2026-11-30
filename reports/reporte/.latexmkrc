# latexmk main.tex  ->  main.pdf (pdflatex + bibtex)
$pdf_mode = 1;
$bibtex_use = 2;
$pdflatex = 'pdflatex -interaction=nonstopmode -halt-on-error -file-line-error %O %S';
@default_files = ('main.tex');
$clean_ext = 'bbl nav snm vrb synctex.gz run.xml';
