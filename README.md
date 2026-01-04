Download the zip file or clone the repo.

Open the folder in a text editor.

Create a virtual environment named 'venv' by typing `python -m venv venv` in your terminal on windows.

Activate the environment by typing `venv\Scripts\activate` into your terminal.

Use `pip install -r requirements.txt` to install all the dependencies/libraries in the requirements.txt file.

Create a .env file, add your OpenAI API key and your database path as an environment variable
`OPENAI_API_KEY="your_api_key"`
`DB_PATH="your_db_path"`
`DATA_PATH="your_data_path"`

Run program with the following command: `python -m streamlit run ui/streamlit_app.py`
