# RAG from Scratch

A minimal, professional implementation of Retrieval-Augmented Generation (RAG) using pure Python and SQLite databases. This project demonstrates the core concepts of RAG without relying on heavy frameworks or external dependencies.

## Features

- **Retrieval-Augmented Generation**: Combines information retrieval with generative models.
- **Bare Python**: Minimal dependencies for maximum transparency and control.
- **SQLite Storage**: Lightweight, file-based database for storing and retrieving documents.
- **Modular Design**: Easy to understand, extend, and integrate.

## Getting Started

### Prerequisites

- Python 3.8+
- SQLite (included with Python's `sqlite3` module)

### Installation

Clone the repository:

```bash
git clone https://github.com/HarelAmezcua/rag-scratch.git
cd rag_scratch
```

Install dependencies (if any):

```bash
pip install -r requirements.txt
```

### Usage

1. **Prepare your documents**: Add your data to the SQLite database using the provided scripts.
2. **Run retrieval**: Use the retrieval module to fetch relevant documents.
3. **Generate answers**: Use the generation module to produce responses augmented by retrieved data.

Example:

```bash
python main.py --query "What is retrieval-augmented generation?"
```

## Project Structure

```
rag_scratch/
├── data/           # Sample data and database scripts
├── retrieval/      # Document retrieval logic
├── generation/     # Simple generative model
├── main.py         # Entry point
└── README.md
```

## Contributing

Contributions are welcome! Please open issues or submit pull requests for improvements.

## License

This project is licensed under the MIT License.