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
