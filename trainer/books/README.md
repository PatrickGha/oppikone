# Shakespeare typing collection

The bundled gzip archive contains ordered, keyboard-friendly passages from William Shakespeare (1564–1616). The English collection uses all 44 works in the public-domain complete works, ebook 100. The Finnish collection is the 36 plays translated by Paavo Cajander (1846–1913), plus his thirty standalone sonnet translations in *Runoelmia* (1914). Each book retains its author/translator and ebook source URL in the installed database.

Sources: https://www.gutenberg.org/ebooks/100 and https://www.gutenberg.org/ebooks/author/4531 (Finnish titles), https://www.gutenberg.org/ebooks/13318 (sonnets). The source texts are public domain in Finland and the United States. The archive consists of normalized public-domain text, with the original ebook headers, trademark notices, license boilerplate, cast lists and standalone speaker headings removed. Some typographic punctuation and accented letters have been converted to characters present on the basic Finnish or US keyboard; long sentences are split at word boundaries for practice. Two Finnish texts required correction of mojibake in their transcription.

The archive is processed into the curriculum database at installation. `prepare_books.py` documents the normalization used to prepare the archive from the numbered UTF-8 source files; `finnish.tsv` lists the Finnish source editions.
