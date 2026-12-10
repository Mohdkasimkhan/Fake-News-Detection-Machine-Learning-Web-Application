# TruthLens AI – Fake News Detection System

An AI-powered Fake News Detection Web Application that helps users analyze news articles, identify potentially misleading information, and evaluate the credibility of online content.

## 🚀 Features

- **Fake News Detection:** Machine learning-based news classification using TF-IDF and Scikit-learn.
- **AI Fact Checking:** Uses Google Gemini and Tavily to assist with news verification.
- **URL Extraction:** Extracts news article content directly from URLs.
- **Sentiment Analysis:** Analyzes the sentiment and emotional tone of news content.
- **User Authentication:** Secure signup and login using JWT authentication.
- **Analysis History:** Stores previous analyses for authenticated users.
- **Interactive Dashboard:** React-based user interface with data visualizations.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, Vite |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Backend | Python, Flask |
| Database | MongoDB |
| Machine Learning | Scikit-learn, TF-IDF |
| AI | Google Gemini |
| Fact Checking | Tavily, Trafilatura |
| Authentication | JWT |
| Sentiment Analysis | VADER |

## 🏗️ Project Structure

```text
fake-news-detection-system/
│
├── backend/
│   ├── models/
│   ├── app.py
│   ├── auth.py
│   ├── db.py
│   ├── predict.py
│   ├── preprocess.py
│   ├── fact_check_service.py
│   ├── gemini_service.py
│   ├── evidence_service.py
│   ├── sentiment_service.py
│   ├── history.py
│   ├── url_service.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── config.js
│   │   └── main.jsx
│   └── package.json
│
├── dataset/
├── archive/
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Mohdkasimkhan/Fake-News-Detection-Machine-Learning-Web-Application.git

cd fake-news-detection-system
```

### 2. Backend Setup

```bash
cd backend

python -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file inside the backend directory and configure the required credentials:

```env
MONGO_URI=your_mongodb_connection_string
JWT_SECRET_KEY=your_jwt_secret
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Run the backend:

```bash
python app.py
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Open the local URL displayed by Vite in your browser.

## 🔌 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Backend health check |
| `/predict` | POST | News classification |
| `/fact-check` | POST | AI-assisted fact checking |
| `/extract-url` | POST | Extract news from URL |
| `/sentiment` | POST | Sentiment analysis |
| `/signup` | POST | User registration |
| `/login` | POST | User login |
| `/history` | GET | Retrieve analysis history |

## 🌐 Live Deployment

**Backend:** https://truthlens-ai-backend-hsn8.onrender.com

**Frontend:** Add your deployed frontend URL here.

## 🔐 Security

- Passwords are stored using secure password hashing.
- JWT-based authentication protects user sessions.
- API keys and database credentials should be stored in environment variables.
- Sensitive configuration files should never be committed to GitHub.

## 🔮 Future Improvements

- Improve model accuracy with larger and more diverse datasets.
- Add multilingual news analysis.
- Enhance evidence-based verification.
- Expand news-source credibility analysis.
- Improve dashboard analytics and reporting.

## 👨‍💻 Developer

**Mohd Kasim Khan**

B.Tech – Computer Science and Engineering  
GLA University

GitHub: https://github.com/Mohdkasimkhan

## 🌐 Live Deployment
- **Live Demo (Frontend):** https://truthlens-ai-git-main-kasim-khan.vercel.app/
- **Backend API:** https://truthlens-ai-backend-hsn8.onrender.com

---
## 📸 Project Screenshots

### Application Preview

![Screenshot 1](screenshots/screenshot-01.png)

![Screenshot 2](screenshots/screenshot-02.png)

![Screenshot 3](screenshots/screenshot-03.png)

![Screenshot 4](screenshots/screenshot-04.png)

![Screenshot 5](screenshots/screenshot-05.png)

![Screenshot 6](screenshots/screenshot-06.png)

![Screenshot 7](screenshots/screenshot-07.png)

![Screenshot 8](screenshots/screenshot-08.png)

![Screenshot 9](screenshots/screenshot-09.png)

![Screenshot 10](screenshots/screenshot-10.png)

*TruthLens AI – Helping users evaluate news credibility through Machine Learning and Artificial Intelligence.*