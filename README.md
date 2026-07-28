# Smart Study Generator

An AI-powered study assistant that helps students create personalized study plans, learn from uploaded notes, generate revision material, and track their academic progress.

## Project Files

```text
smart-study-generator/
│
├── index.html
├── style.css
├── app.py
├── Computer_Science_Notes.txt
└── README.md
```

## File Description

### `index.html`

Contains the front-end structure of the Smart Study Generator website. It provides the user interface for entering study goals, subjects, available time, and viewing generated study plans.

### `style.css`

Contains the visual styling for the web application, including layout, colors, typography, buttons, forms, dashboard sections, and responsive design.

### `app.py`

Contains the Python backend logic for the project. It processes student input, reads study notes, generates study plans, and can be extended to connect with IBM watsonx.ai, IBM Granite models, and RAG-based learning features.

### `Computer_Science_Notes.txt`

Contains sample Computer Science study material used as the knowledge source for the Smart Study Generator. The application can use these notes to create summaries, quizzes, flashcards, and revision recommendations.

## Features

- Personalized study plan generation
- Subject and goal-based study scheduling
- Study material retrieval from uploaded notes
- AI-generated summaries and revision guidance
- Quiz and flashcard generation
- Weak-topic identification
- Study progress tracking
- Simple and responsive web interface

## How It Works

1. The student enters study details through the web interface.
2. The application uses the provided details to generate a study schedule.
3. `Computer_Science_Notes.txt` acts as the knowledge base for learning content.
4. The system can generate summaries, practice questions, flashcards, and revision tasks.
5. Students can use the generated plan to stay organized and improve learning consistency.

## Installation and Setup

1. Clone or download this project.

```bash
git clone <repository-url>
cd smart-study-generator
```

2. Install the required Python dependencies.

```bash
pip install flask
```

3. Run the Python application.

```bash
python app.py
```

4. Open the local URL shown in the terminal, usually:

```text
http://127.0.0.1:5000
```

## Technology Used

- HTML — Website structure
- CSS — User interface styling
- Python — Backend logic
- Flask — Web application framework
- Text File Knowledge Base — Study material source
- IBM watsonx.ai / IBM Granite Models — Can be integrated for AI-powered study planning, summaries, and question generation

## Future Enhancements

- Upload PDFs, DOCX files, and multiple notes
- Integrate IBM Granite models for intelligent responses
- Add Retrieval-Augmented Generation (RAG)
- Generate topic-wise quizzes and flashcards
- Add login and student profiles
- Create a progress dashboard
- Support voice-based learning assistance
- Add multilingual support

## License

This project is created for educational and academic purposes.
