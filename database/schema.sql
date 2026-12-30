-- Inkwell V3 SQLite reference schema. run.py creates these tables automatically.

PRAGMA foreign_keys=ON;

CREATE TABLE formatting_profiles (
	profile_id INTEGER NOT NULL, 
	work_type VARCHAR(11) NOT NULL, 
	page_size VARCHAR(20) NOT NULL, 
	margin_mm INTEGER NOT NULL, 
	font_family VARCHAR(80) NOT NULL, 
	font_size_pt NUMERIC(4, 1) NOT NULL, 
	line_spacing NUMERIC(3, 2) NOT NULL, 
	first_line_indent_em NUMERIC(3, 1) NOT NULL, 
	paragraph_spacing_pt INTEGER NOT NULL, 
	new_page_per_chapter BOOLEAN NOT NULL, 
	page_numbers BOOLEAN NOT NULL, 
	guidance JSON NOT NULL, 
	PRIMARY KEY (profile_id), 
	UNIQUE (work_type)
);

CREATE TABLE users (
	user_id INTEGER NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	email VARCHAR(255) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	role VARCHAR(6) NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	session_version INTEGER NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (user_id), 
	UNIQUE (email)
);

CREATE TABLE auth_codes (
	id INTEGER NOT NULL, 
	digest VARCHAR(64) NOT NULL, 
	purpose VARCHAR(20) NOT NULL, 
	email VARCHAR(255) NOT NULL, 
	role VARCHAR(12) NOT NULL, 
	user_id INTEGER, 
	expires_at DATETIME NOT NULL, 
	created_at DATETIME NOT NULL, 
	used_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (digest), 
	FOREIGN KEY(user_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE author_profiles (
	profile_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	bio TEXT, 
	profile_photo VARCHAR(500), 
	preferred_language VARCHAR(40) NOT NULL, 
	genres VARCHAR(255), 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (profile_id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE external_submissions (
	id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	publisher VARCHAR(200) NOT NULL, 
	title VARCHAR(255) NOT NULL, 
	status VARCHAR(40) NOT NULL, 
	sent_date VARCHAR(10), 
	followup_date VARCHAR(10), 
	notes TEXT NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(author_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE INDEX ix_external_submissions_author_id ON external_submissions (author_id);

CREATE TABLE projects (
	project_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	title VARCHAR(255) NOT NULL, 
	work_type VARCHAR(11) NOT NULL, 
	description TEXT, 
	status VARCHAR(21) NOT NULL, 
	cover_path VARCHAR(500), 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (project_id), 
	FOREIGN KEY(author_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE INDEX ix_projects_author_id ON projects (author_id);

CREATE TABLE manuscript_versions (
	version_id INTEGER NOT NULL, 
	project_id INTEGER NOT NULL, 
	version_number INTEGER NOT NULL, 
	content TEXT NOT NULL, 
	word_count INTEGER NOT NULL, 
	change_note VARCHAR(255), 
	is_locked BOOLEAN NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (version_id), 
	UNIQUE (project_id, version_number), 
	FOREIGN KEY(project_id) REFERENCES projects (project_id) ON DELETE CASCADE
);

CREATE TABLE submissions (
	submission_id INTEGER NOT NULL, 
	project_id INTEGER NOT NULL, 
	version_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	status VARCHAR(21) NOT NULL, 
	submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	reviewed_at DATETIME, 
	PRIMARY KEY (submission_id), 
	FOREIGN KEY(project_id) REFERENCES projects (project_id) ON DELETE CASCADE, 
	FOREIGN KEY(version_id) REFERENCES manuscript_versions (version_id), 
	FOREIGN KEY(author_id) REFERENCES users (user_id)
);

CREATE TABLE feedback (
	feedback_id INTEGER NOT NULL, 
	submission_id INTEGER NOT NULL, 
	admin_id INTEGER NOT NULL, 
	feedback_text TEXT NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (feedback_id), 
	FOREIGN KEY(submission_id) REFERENCES submissions (submission_id) ON DELETE CASCADE, 
	FOREIGN KEY(admin_id) REFERENCES users (user_id)
);

INSERT INTO formatting_profiles
(work_type,page_size,margin_mm,font_family,font_size_pt,line_spacing,first_line_indent_em,paragraph_spacing_pt,new_page_per_chapter,page_numbers,guidance) VALUES
('POETRY','A5',22,'Georgia',11.5,1.50,0,0,0,1,'[
 {"topic":"Page size","recommendation":"A5 or a similar small trim","why":"Short lines sit comfortably on a small page, and generous white space around a poem helps it breathe."},
 {"topic":"Line breaks","recommendation":"Keep your own line breaks exactly as written","why":"In poetry, where a line ends is part of the meaning. The software should never re-wrap your lines."},
 {"topic":"Stanza spacing","recommendation":"One blank line between stanzas","why":"A visible gap signals a shift in thought or image."},
 {"topic":"Page breaks","recommendation":"Start each poem on a new page, unless poems are very short","why":"It gives each poem its own space; you decide where to relax this."},
 {"topic":"Title placement","recommendation":"Title above the poem, left-aligned or centred consistently","why":"Consistency helps readers recognise where a poem begins."}]'),
('SHAYARI','A5',22,'Georgia',12,1.60,0,0,0,1,'[
 {"topic":"Couplet layout","recommendation":"Keep each sher together on one page, lines centred or consistently aligned","why":"A sher is a complete thought in two lines; splitting it across pages weakens it."},
 {"topic":"Spacing","recommendation":"Extra space between couplets","why":"Each couplet stands alone, so readers need a visual pause."},
 {"topic":"Script and font","recommendation":"Choose a font that fully supports your script (Urdu, Devanagari, Latin)","why":"Missing glyphs or poor joins damage readability."}]'),
('NOVEL','A5',20,'Georgia',11,1.40,1.5,0,1,1,'[
 {"topic":"Page size","recommendation":"A5 or 5.5 x 8.5 in","why":"Common trade paperback sizes are comfortable to hold and economical to print."},
 {"topic":"Paragraphs","recommendation":"Indent the first line; no extra space between paragraphs","why":"Long prose reads more smoothly and uses fewer pages. The first paragraph after a heading is usually not indented."},
 {"topic":"Chapters","recommendation":"Start each chapter on a new page with a title","why":"It signals a pause in the story and gives readers a natural place to stop."},
 {"topic":"Header and footer","recommendation":"Page numbers in the footer; book or author title in the header","why":"Readers can find their place quickly."},
 {"topic":"Line spacing","recommendation":"About 1.3 to 1.5","why":"Tight spacing tires the eye; very loose spacing looks like a draft."}]'),
('SHORT_STORY','A5',22,'Georgia',11.5,1.45,1.5,0,0,1,'[
 {"topic":"Title","recommendation":"Centred title with space beneath, byline below it","why":"A clear opening helps the reader settle in."},
 {"topic":"Body text","recommendation":"Readable serif, first-line indent, no gaps between paragraphs","why":"It follows the conventions readers already know from printed fiction."},
 {"topic":"Scene breaks","recommendation":"Use a blank line with a centred ornament","why":"A visible break shows a change of time or place."}]'),
('ESSAY','A4',25,'Georgia',11.5,1.50,0,8,0,1,'[
 {"topic":"Headings","recommendation":"Use clear subheadings for long essays","why":"They show the structure of your argument."},
 {"topic":"Paragraphs","recommendation":"Space between paragraphs, no indent","why":"Argumentative writing is easier to scan this way."},
 {"topic":"Quotations","recommendation":"Set longer quotes as indented block quotes","why":"It separates your voice from the source."}]'),
('ARTICLE','A4',25,'Georgia',11,1.50,0,8,0,1,'[
 {"topic":"Headline and standfirst","recommendation":"Strong title followed by one summarising sentence","why":"Readers decide in seconds whether to continue."},
 {"topic":"Paragraph length","recommendation":"Short paragraphs of 2 to 4 sentences","why":"Shorter blocks are easier to read on screen."}]'),
('OTHER','A5',22,'Georgia',11.5,1.50,0,6,0,1,'[
 {"topic":"General","recommendation":"Readable serif at 11 to 12 pt with comfortable margins","why":"A sensible default until we know more about your work."}]');
