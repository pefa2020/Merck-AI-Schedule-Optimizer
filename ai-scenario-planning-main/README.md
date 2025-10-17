# Frontend
```bash
pnpm install
pnpm dev
```

Your app should now be running on [localhost:3000](http://localhost:3000/).

# Maven Server
## MPXJ Java Setup & Installation
1. Navigate to the project directory:
   ```sh
   cd spring-mpp-parser/
   ```
2. Install Java and Maven:
   - Use WSL terminal for Windows
   - **macOS:**
     ```sh
     brew install maven
     ```
   - **Ubuntu/Linux:**
     ```sh
     sudo apt install maven
     ```
   - **Windows (using Chocolatey):**
     ```sh
     choco install maven
     ```

3. Build the project:
   - **macOS/Linux:**
     ```sh
     ./mvnw clean install
     ```
   - **Windows:**
     ```sh
     mvnw.cmd clean install 
     ```

4. Run the application:
   - **macOS/Linux:**
     ```sh
     ./mvnw spring-boot:run
     ```
   - **Windows:**
     ```sh
     mvnw.cmd spring-boot:run
     ```

Alternatively, you can install Maven globally:
   ```sh
   brew install maven
   ```

# Python Server
## Python Query Project Task
Additionally, a Python query project is included to process and analyze data from the json link.

```sh
cd fastapi-task-scheduler
pip install fastapi uvicorn sqlalchemy psycopg2-binary pandas

pip install spacy
python -m spacy download en_core_web_sm

pip install holidays
pip install python-multipart
```

### Running the Python Query Service
1. Navigate to the project directory:
   ```sh
   cd fastapi-task-scheduler
   ```
2. Run the service:
   ```sh
   python -m uvicorn main:app --reload
   ```

# Future Development
1. Outputting a .mpp file/gantt chart:
   ```sh
   The Project converts the .mpp file to a simple json format using MPXJ. This json format only keeps the most important information and skips on things like which tasks are headers and which tasks are its subheaders. Generating a Json that keeps all the information is essential to produce a .mpp file as an output. This can be accomplished by doing the following
   - First convert the .mpp to xml then xml to json
   - Use WSL terminal
     ```sh
     sudo snap install yq
     ```
  - Command to convert xml to json
    ```sh
     yq --input-format=xml --output-format=json '.' input.xml > output.json # change file names
     ```
   This json output should replace the json output received from MPXJ.
   The edited json can be converted back to XML which can be imported to MS project to get the .mpp.
   ```
2. Implementing a 7-day work week:
   ```sh
   The project is based on a 5-day work week. To implement a 7-day work week along with the 5-day work week the implemented functions need to be replicated without the dependency on the weekend(Saturday and Sunday).
   ```

# Python Notebooks in Notebooks folder
1. Using LLM
   ```sh
   1. Notebook1.ipynb
      - Sets up Gemini and LangChain connections. Able to load Excel files, convert the data, and send basic prompts to Gemini for scheduling guidance.

   2. Notebook2.ipynb
      - Adds advanced logic, including holiday filtering, dependency parsing, and data cleaning. Useful for testing and refinement.

   3. Notebook3.ipynb
      - A polished version of the above notebooks. Emphasizes streamlined code and well-structured AI responses.
   ```
2. Using LLM and Python functions
   ```sh
   This Notebook has all the Python functions that LLM references to perform tasks on the .mpp file.
   ```
