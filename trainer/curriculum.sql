-- The offline curriculum is generated from curriculum_data.py by build_curriculum.py.
CREATE TABLE attribution (credits TEXT NOT NULL);
CREATE TABLE sections (
    id INTEGER PRIMARY KEY,
    part INTEGER NOT NULL,
    number INTEGER NOT NULL,
    title TEXT NOT NULL,
    source_url TEXT NOT NULL,
    material TEXT NOT NULL,
    UNIQUE(part, number)
);
CREATE TABLE exercises (
    id INTEGER PRIMARY KEY,
    section_id INTEGER NOT NULL REFERENCES sections(id),
    position INTEGER NOT NULL,
    language TEXT NOT NULL,
    title TEXT NOT NULL,
    task TEXT NOT NULL,
    hint TEXT NOT NULL,
    starter TEXT NOT NULL,
    expected TEXT NOT NULL,
    requirements TEXT NOT NULL,
    material TEXT NOT NULL,
    input TEXT NOT NULL,
    UNIQUE(section_id, position)
);
CREATE TABLE exercise_files (
    exercise_id INTEGER NOT NULL REFERENCES exercises(id),
    name TEXT NOT NULL,
    content TEXT NOT NULL,
    expected TEXT,
    PRIMARY KEY(exercise_id, name)
);
-- Shared read-only typing material. Positions are stable across reinstalls.
CREATE TABLE typing_books (
    id INTEGER PRIMARY KEY,
    language TEXT NOT NULL CHECK(language IN ('fi','us')),
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    translator TEXT NOT NULL,
    source_url TEXT NOT NULL,
    passage_count INTEGER NOT NULL CHECK(passage_count > 0)
);
CREATE TABLE typing_passages (
    book_id INTEGER NOT NULL REFERENCES typing_books(id),
    position INTEGER NOT NULL,
    text TEXT NOT NULL,
    PRIMARY KEY(book_id, position)
) WITHOUT ROWID;
CREATE TABLE typing_words (
    language TEXT NOT NULL,
    position INTEGER NOT NULL,
    word TEXT NOT NULL,
    letter_mask INTEGER NOT NULL,
    frequency INTEGER NOT NULL,
    PRIMARY KEY(language, position)
) WITHOUT ROWID;
CREATE TABLE typing_alphabet (
    language TEXT NOT NULL,
    letter TEXT NOT NULL,
    frequency INTEGER NOT NULL,
    PRIMARY KEY(language, letter)
) WITHOUT ROWID;
CREATE TABLE typing_bigrams (
    language TEXT NOT NULL,
    previous TEXT NOT NULL,
    following TEXT NOT NULL,
    frequency INTEGER NOT NULL,
    PRIMARY KEY(language, previous, following)
) WITHOUT ROWID;
