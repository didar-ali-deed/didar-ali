export const profile = {
  name: "Didar Ali",
  roleLine: "Data Analysis · AI/ML Engineering · Python Development",
  location: "Rawalpindi, Pakistan",
  email: "didarali1129@gmail.com",
  phone: "+92 342 0032958",
  github: "https://github.com/didar-ali-deed",
  linkedin: "https://linkedin.com/in/didar-ali-deed",
  photo: "/profile/portrait.png",
  resumes: [
    {
      label: "Data Analyst CV",
      href: "/resumes/Didar_Ali_Data_Analyst_Resume.pdf",
    },
    {
      label: "AI/ML Engineer CV",
      href: "/resumes/Didar_Ali_AI_ML_Engineer_Resume.pdf",
    },
    {
      label: "Python Developer CV",
      href: "/resumes/Didar_Ali_Python_Software_Engineer_CV.pdf",
    },
  ],
  summary: [
    "I am a Computer Systems Engineering graduate from the University of Engineering and Technology (UET), Peshawar, with a strong interest in building practical solutions through data, artificial intelligence, and software engineering.",
    "My professional experience includes working as an AI Engineer at Xflow Research, where I contributed to OCR-based document processing, identity verification, face recognition, anti-spoofing, and e-passport verification workflows. Alongside my industry experience, I have published research in Speech Emotion Recognition using Wav2Vec2 and developed projects involving machine learning, business intelligence, data analytics, NLP, and backend development.",
    "I primarily work with Python and SQL, along with tools and frameworks such as Pandas, NumPy, Scikit-learn, TensorFlow, PyTorch, Power BI, FastAPI, and Docker. My interests span the complete journey from data collection and preprocessing to analysis, model development, evaluation, and application deployment.",
    "I enjoy solving technical problems, exploring new technologies, and translating complex requirements into reliable, practical solutions. I am continuously developing my expertise across data analytics, AI/ML, and Python-based application development, with a focus on writing clean code, maintaining data quality, and building solutions that deliver measurable value.",
  ],
  availability: "Available for opportunities",
  heroStats: [
    { value: "1M", label: "validated taxi trips" },
    { value: "93.66%", label: "BERT test accuracy" },
    { value: "10 stages", label: "identity workflow" },
  ],
};

export const experience = [
  {
    role: "AI Engineer I",
    company: "Xflow Research Inc.",
    location: "Islamabad",
    period: "Feb 2026 – May 2026",
    points: [
      "Built OCR pipelines for ID cards and passports with field-level validation.",
      "Developed face-recognition and anti-spoofing workflows for identity verification, and integrated NFC e-passport chip reading.",
      "Connected OCR, MRZ parsing, NFC, and verification logic in multi-stage backend workflows; tested and debugged the pipeline with Git and SDLC practices.",
    ],
  },
];

export type Discipline =
  "Data Analysis" | "AI/ML Engineering" | "Python Development";

export type Project = {
  number: string;
  title: string;
  type: string;
  description: string;
  impact: string;
  tags: string[];
  bullets: string[];
  image?: string;
  imageLabel?: string;
  metrics?: string[];
  disciplines: Discipline[];
  repository?: string;
  demo?: string;
  demoNote?: string;
};

export const projects: Project[] = [
  {
    number: "01",
    title: "NYC Taxi Pulse",
    type: "Data Analysis · Business Intelligence",
    disciplines: ["Data Analysis"],
    description:
      "An end-to-end Python, SQL, and Power BI analysis of public NYC TLC Yellow Taxi trips, covering demand, revenue, pickup zones, and time patterns.",
    impact: "1M validated trips · $27.30M recorded revenue",
    tags: ["Python", "SQL", "SQLite", "Power BI"],
    image: "/projects/nyc-taxi-analytics.png",
    imageLabel: "POWER BI / ANALYTICS",
    metrics: [
      "18:00 peak · 71,329 trips",
      "JFK · 49,673 pickups",
      "Card-trip recorded tips · 25.21% average",
    ],
    repository: "https://github.com/didar-ali-deed/nyc-taxi-pulse",
    bullets: [
      "Built a reproducible workflow from public TLC Parquet ingestion through pandas/NumPy cleaning, SQLite modeling, analytical SQL, and dashboard design.",
      "Retained 1,000,000 cleaned trips from January 1 through February 28, 2023 after validation and filtering.",
      "Found that 18:00 was the busiest pickup hour with 71,329 trips; JFK Airport led pickup volume with 49,673 trips and $3.90M in recorded revenue.",
      "Built a Streamlit dashboard, Python visualizations, and a Power BI report specification for demand, revenue, geography, and time patterns.",
    ],
  },
  {
    number: "02",
    title: "NovaCart E-Commerce Analytics",
    type: "Data Analysis · Business Intelligence",
    disciplines: ["Data Analysis"],
    description:
      "A synthetic e-commerce case study that combines data cleaning, 25 SQLite business queries, and a four-page Power BI report for sales, profitability, customers, returns, and operations.",
    impact: "$16.44M revenue · 29.98% profit margin",
    tags: ["Python", "Pandas", "SQLite", "Power BI", "DAX"],
    image: "/projects/novacart-ecommerce-analytics.png",
    imageLabel: "POWER BI / E-COMMERCE",
    repository:
      "https://github.com/didar-ali-deed/novacart-ecommerce-analytics",
    metrics: ["$16.44M revenue", "$4.93M profit", "7.07% return rate"],
    bullets: [
      "Audited, cleaned, and validated six raw CSV tables with Pandas, then modeled the data in SQLite and wrote 25 business queries.",
      "Built a four-page Power BI dashboard with a relational model, DAX measures, and Power Query transformations.",
      "Reported $16.44M revenue, $4.93M profit, 29.98% margin, and 7.07% returns; the figures come from synthetic case-study data.",
    ],
  },
  {
    number: "09",
    title: "UCI Retail Observatory",
    type: "Data Analytics / Machine Learning / Power BI",
    disciplines: ["Data Analysis", "AI/ML Engineering", 'Python Development'],
    description:
      "A 25-stage Python and SQL pipeline for historical UCI retail data, " +
      "with data validation, business analysis, next-day sales forecasting, " +
      "and a three-page Power BI report.",
    impact: "1.04M accepted rows / 8.1% lower holdout MAE vs baseline",
    tags: ["Python", "Pandas", "SQL", "scikit-learn", "Power BI"],
    image: "/projects/uci-retail-observatory.png",
    imageLabel: "POWER BI / EXECUTIVE OVERVIEW",
    repository:
      "https://github.com/didar-ali-deed/advanced-data-analytics-ml-pipeline",
    metrics: [
      "1,044,843 accepted source rows",
      "GBP 20.53M recorded gross sales",
      "142-day historical holdout",
    ],
    bullets: [
      "Processed 1,067,371 source rows through 25 stages, retaining " +
      "1,044,843 and quarantining 22,528.",
      "Built relational tables, 22 business SQL queries, statistical " +
      "analyses, and three completed Power BI report pages.",
      "Compared next-day forecasting models with chronological splits " +
      "and expanding-window cross-validation.",
      "Selected Ridge regression: holdout MAE GBP 11,275.68, " +
      "8.1% below the same-weekday baseline over 142 days. " +
      "This historical evaluation does not establish future performance.",
      "Used Daqing Chen's UCI Online Retail II dataset (CC BY 4.0). " +
      "Source and attribution: https://doi.org/10.24432/C5CG6D.",
    ],
  },
  {
    number: "03",
    title: "Identity Verification System",
    type: "Python Backend · AI Engineering",
    disciplines: ["AI/ML Engineering", "Python Development"],
    description:
      "A KYC workflow that combines document and biometric checks, weighted identity scoring, decision rules, and an auditable review process.",
    impact: "10 pipeline stages · 9 PostgreSQL tables",
    tags: ["Python", "FastAPI", "PostgreSQL", "Redis", "Celery", "OCR"],
    image: "/projects/identity-verification.png",
    imageLabel: "KYC / DOCUMENT INTELLIGENCE",
    repository:
      "https://github.com/didar-ali-deed/Identity-Verification-System",
    metrics: [
      "10 verification stages",
      "5-channel weighted score",
      "11 hard-rule overrides",
    ],
    bullets: [
      "Built a FastAPI pipeline for MRZ/VIZ extraction and normalization, cross-validation, liveness checks, duplicate detection, watchlist screening, and decisioning.",
      "Implemented asynchronous processing with Redis and Celery, JWT authentication, and nine PostgreSQL tables for immutable stage results and audit logs.",
      "Delivered a React admin dashboard with stage evidence and score charts; packaged the service with Docker Compose and Nginx and configured GitHub Actions CI/CD.",
    ],
  },
  {
    number: "04",
    title: "Face Recognition & Liveness Service",
    type: "Computer Vision · Python API",
    disciplines: ["AI/ML Engineering", "Python Development"],
    description:
      "A KYC-oriented vision service for face detection, face matching, liveness checks, and comparing a selfie with the portrait stored on an e-passport chip.",
    impact: "Face matching · Anti-spoofing · NFC DG2",
    tags: ["Python", "FastAPI", "MTCNN", "InceptionResNetV1", "OpenCV"],
    image: "/projects/face-recognition-liveness.png",
    imageLabel: "FACE MATCHING / LIVENESS",
    metrics: ["Face detection", "Face matching", "37 tests documented"],
    bullets: [
      "Built face detection and matching with MTCNN and InceptionResNetV1/VGGFace2.",
      "Combined anti-spoofing checks for liveness detection and added NFC e-passport DG2 face-image decoding for document-to-selfie comparison.",
      "Documented automated coverage for vision modules, validation, and API behavior.",
    ],
  },
  {
    number: "05",
    title: "Speech Emotion Recognition",
    type: "Published Research · Audio ML",
    disciplines: ["AI/ML Engineering"],
    description:
      "A Wav2Vec2-based audio ML pipeline trained on RAVDESS and TESS to classify emotion from speech, with noise-robust evaluation and deployable inference.",
    impact: "79.01% accuracy · Published in 2025",
    tags: ["Python", "PyTorch", "Wav2Vec2", "Librosa", "Transformers"],
    image: "/projects/speech-emotion-recognition.png",
    imageLabel: "WAV2VEC2 / AUDIO ML",
    repository: "https://github.com/didar-ali-deed/Vocal-Sentiment-SER",
    metrics: ["79.01% accuracy", "RAVDESS + TESS", "Noise-robust evaluation"],
    bullets: [
      "Built audio preprocessing, batched feature extraction, Wav2Vec2 fine-tuning, validation monitoring, and model evaluation.",
      "Used noise augmentation and tested performance under environmental noise; the published study reports 79.01% accuracy.",
      "Published as “Vocal Sentiments: Transformer-Based Speech Emotion Recognition” in VFAST Transactions on Software Engineering (2025).",
    ],
  },
  {
    number: "06",
    title: "AI Health Super App",
    type: "Applied ML · Python Application",
    disciplines: ["AI/ML Engineering", "Python Development"],
    description:
      "A multi-model health screening demo with separate prediction workflows for tabular data, voice features, and chest X-ray images, plus login and prediction history.",
    impact: "3 model pathways · reported 88–92% accuracy",
    tags: ["Python", "XGBoost", "TensorFlow", "Keras", "Streamlit", "SQLite"],
    image: "/projects/health-ai-super-app.png",
    imageLabel: "ML / HEALTHCARE AI",
    repository: "https://github.com/didar-ali-deed/health-ai-super-app",
    demo: "https://health-ai-super-app-deed.streamlit.app",
    demoNote:
      "The Streamlit demo may need a moment to wake up after inactivity.",
    metrics: ["Diabetes · ~88%", "Parkinson’s · ~91%", "Pneumonia · ~92%"],
    bullets: [
      "Built three reported model pathways: XGBoost for diabetes, a deep neural network for Parkinson’s screening, and a CNN for pneumonia X-rays.",
      "Added authentication, SQLite-backed user records, prediction history, and a Streamlit interface; extended the application with a FastAPI web experience.",
      "The reported model accuracies are approximately 88% for diabetes, 91% for Parkinson’s, and 92% for pneumonia.",
    ],
  },
  {
    number: "07",
    title: "Sentiment Analysis Lab",
    type: "NLP · Full-stack ML",
    disciplines: ["AI/ML Engineering", "Python Development"],
    description:
      "A combined sentiment-analysis project covering fine-tuned BERT inference through FastAPI and React, plus a lightweight DistilBERT web app with single-text and batch analysis.",
    impact: "93.66% BERT test accuracy · Lightweight ONNX inference",
    tags: ["BERT", "DistilBERT", "FastAPI", "Flask", "React", "ONNX Runtime"],
    image: "/projects/sentiment-intelligence-lab.png",
    imageLabel: "SENTIMENT ANALYSIS / NLP APP",
    repository: "https://github.com/didar-ali-deed/sentiment-analysis-app",
    metrics: [
      "93.66% BERT test accuracy",
      "Single-text inference",
      "Batch sentiment insights",
    ],
    bullets: [
      "Fine-tuned bert-base-uncased on IMDb, reporting 93.66% test accuracy and F1-score.",
      "Built a FastAPI inference workflow with a React interface for sentiment predictions and confidence visualization.",
      "Also served a DistilBERT SST-2 model through a Flask REST app using ONNX Runtime; the CV reports reducing its dependency footprint from about 700 MB to about 10 MB.",
      "The Sentiment Lab interface supports individual text scoring, batch insights, confidence metadata, and a model card.",
    ],
  },
  {
    number: "08",
    title: "Multi-Source Job Data Scraper",
    type: "Data Engineering · Automation",
    disciplines: ["Python Development"],
    description:
      "A Python and Playwright collection pipeline that brings job listings together and keeps the final dataset clean and useful.",
    impact: "Automated collection · Deduplicated records",
    tags: ["Python", "Playwright", "Data Pipelines", "Deduplication"],
    image: "/projects/job-data-scraper.png",
    imageLabel: "WEB SCRAPING / DATA PIPELINE",
    bullets: [
      "Built a Python/Playwright pipeline for collecting job data from multiple sources.",
      "Added deduplication logic to reduce repeated listings.",
      "Structured scraped records into a more consistent dataset for analysis.",
    ],
  },

];

export const skillGroups = [
  {
    label: "Data Analysis",
    icon: "chart",
    items: [
      "SQL",
      "Pandas",
      "NumPy",
      "Power BI",
      "DAX",
      "Power Query",
      "Excel",
      "SQLite",
      "PostgreSQL",
      "Matplotlib",
      "Seaborn",
    ],
  },
  {
    label: "AI / Machine Learning",
    icon: "brain",
    items: [
      "PyTorch",
      "TensorFlow",
      "Keras",
      "Scikit-learn",
      "XGBoost",
      "Transformers",
      "BERT",
      "Wav2Vec2",
      "Librosa",
      "OpenCV",
      "OCR",
      "MTCNN",
      "DeepFace",
    ],
  },
  {
    label: "Python Engineering",
    icon: "tool",
    items: [
      "FastAPI",
      "Flask",
      "REST APIs",
      "SQLAlchemy",
      "Alembic",
      "Celery",
      "Redis",
      "ONNX Runtime",
    ],
  },
  {
    label: "Languages & Delivery",
    icon: "code",
    items: [
      "Python",
      "SQL",
      "TypeScript",
      "React",
      "C",
      "C++",
      "Bash",
      "Docker",
      "GitHub Actions",
      "Linux",
      "Nginx",
    ],
  },
];

export const education = {
  degree: "B.Sc. Computer Systems Engineering",
  school: "UET Peshawar",
  period: "2021 – 2025",
  result: "CGPA 3.01 / 4.00",
};

export const certifications = [
  {
    title: "Google Data Analytics Professional Certificate",
    provider: "Google · Coursera",
    date: "November 2024",
    image: "/certifications/google-data-analytics.jpg",
  },
  {
    title: "Google Cybersecurity Professional Certificate",
    provider: "Google · Coursera",
    date: "September 2024",
    image: "/certifications/google-cybersecurity.jpg",
  },
  {
    title: "AI Python for Beginners",
    provider: "DeepLearning.AI",
    date: "Course completion",
  },
];

export const publication = {
  title: "Vocal Sentiments: Transformer-Based Speech Emotion Recognition",
  publisher: "VFAST Transactions on Software Engineering",
  year: "2025",
  url: "https://www.vfast.org/journals/index.php/VTSE/article/view/2174",
  description:
    "Published research on using transformer-based speech representations to identify emotional signals in voice.",
};

export const navItems = [
  { label: "About", href: "#about" },
  { label: "Experience", href: "#experience" },
  { label: "Projects", href: "#projects" },
  { label: "Education", href: "#education" },
  { label: "Contact", href: "#contact" },
];
