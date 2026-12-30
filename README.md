# TrueFit AI — Integrated Phases 1 to 4

Phase 4 is added to the existing project. This is one combined application, not a separate project.

## Included phases
- **Phase 1:** responsive frontend, image selection and preview.
- **Phase 2:** Flask backend, image validation and upload storage.
- **Phase 3:** registration, login, password hashing, SQLite database, sessions and protected dashboard.
- **Phase 4:** MediaPipe body-pose landmarks, annotated pose preview and relative shoulder/hip/torso pixel proportions.

## Requirements
- Python 3.13 (64-bit)
- VS Code
- Internet connection for package installation

## Windows setup (PowerShell)
1. Extract this ZIP and open the `TrueFit_AI_Phases_1_2_3` folder in VS Code.
2. Open Terminal > New Terminal. Make sure it is the folder containing `app.py`.
3. Create a virtual environment:

   `py -3.13 -m venv venv`

4. Activate it:

   `.\venv\Scripts\Activate.ps1`

   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.
5. Install packages:

   `python -m pip install --upgrade pip`

   `python -m pip install -r requirements.txt`

6. Start the website:

   `python app.py`

7. Open `http://127.0.0.1:5000`.

## Important folder rules
- Keep `backend` lowercase.
- `routes.py`, `auth.py` and `body_analysis.py` must be directly inside `backend`.
- `templates`, `static`, `utils` and `database` stay beside `app.py`.
- Never put source files inside `venv`.

## Test Phase 4
1. Register and log in.
2. Open Dashboard > Virtual Try-On.
3. Upload a clear, front-facing person photo with shoulders and hips visible.
4. Upload a clothing photo and select Top, Pants or Dress.
5. Submit. The result should show the images, detected pose preview and relative pixel proportions.

## Limitations
- If the body pose or shoulders/hips are not detected, use a clearer front-facing image.
- Pixel measurements are not centimetres and do not provide an exact clothing size.
- Phase 4 detects body pose and image proportions. It does not yet generate a virtual try-on image.
- The upload limit remains 10 MB per request. Before public deployment, configure a strong `SECRET_KEY`, HTTPS, CSRF protection and secure private image storage.
