
# AI Virtual Try-On Video Generator

This project is a full-stack web application that allows users to perform a "virtual try-on" for clothing items. Users can upload an image of a garment, and the application uses a powerful AI model (IP-Adapter with Stable Diffusion XL) to generate a video of a model wearing that specific item in various scenes and poses based on a text prompt.

---

# (Persian / فارسی)
# تولیدکننده ویدئوی پوشیدن لباس مجازی با هوش مصنوعی

این پروژه یک وب اپلیکیشن کامل است که به کاربران امکان می‌دهد لباس‌ها را به صورت "مجازی" امتحان کنند. کاربران می‌توانند تصویری از یک لباس را آپلود کنند و برنامه با استفاده از یک مدل هوش مصنوعی قدرتمند (IP-Adapter به همراه Stable Diffusion XL)، ویدئویی از یک مدل در حال پوشیدن آن لباس خاص در صحنه‌ها و حالت‌های مختلف بر اساس دستور متنی، تولید می‌کند.

---

## Features

-   **Image-based Virtual Try-On**: Upload an image of any clothing item.
-   **AI-Powered Generation**: Utilizes the IP-Adapter model to transfer the clothing's style and texture onto a model.
-   **Customizable Scenarios**: Guide the video's narrative with custom text prompts and scenarios.
-   **Model Selection**: Choose between a female, male, or child model.
-   **Automatic Video Creation**: Automatically generates multiple image frames and stitches them into a final video using FFmpeg.
-   **Simple Web Interface**: Easy-to-use interface for uploading files and entering details.

---
## (فارسی) ویژگی‌ها

-   **پوشیدن مجازی مبتنی بر تصویر**: آپلود تصویر هر نوع آیتم لباس.
-   **تولید با هوش مصنوعی**: استفاده از مدل IP-Adapter برای انتقال استایل و بافت لباس به یک مدل.
-   **سناریوهای قابل تنظیم**: کارگردانی روایت ویدئو با استفاده از دستورات متنی و سناریوهای دلخواه.
-   **انتخاب مدل**: امکان انتخاب بین مدل خانم، آقا یا کودک.
-   **ساخت خودکار ویدئو**: تولید خودکار چندین فریم تصویر و ترکیب آن‌ها برای ساخت ویدئوی نهایی با استفاده از FFmpeg.
-   **رابط کاربری ساده**: رابط کاربری آسان برای آپلود فایل و وارد کردن جزئیات.

---

## Prerequisites

Before you begin, ensure you have the following installed on your system:

-   **Python 3.8+**
-   **pip** (Python package installer)
-   **FFmpeg**: A cross-platform solution to record, convert and stream audio and video.
-   **(Highly Recommended) An NVIDIA GPU with CUDA**: The AI models are extremely resource-intensive. Running this application on a standard CPU will be incredibly slow and may not be feasible.

---
## (فارسی) پیش‌نیازها

قبل از شروع، اطمینان حاصل کنید که موارد زیر روی سیستم شما نصب شده باشند:

-   **پایتون 3.8 به بالا**
-   **pip** (مدیریت پکیج‌های پایتون)
-   **FFmpeg**: ابزاری برای ضبط، تبدیل و استریم فایل‌های صوتی و تصویری.
-   **(بسیار توصیه می‌شود) یک کارت گرافیک NVIDIA با CUDA**: مدل‌های هوش مصنوعی استفاده شده بسیار سنگین هستند. اجرای این برنامه روی یک CPU معمولی به شدت کند خواهد بود و ممکن است عملی نباشد.

---

## Automated Installation (Recommended)

For a quick and easy setup, you can use the provided installation script. This script will automatically check for prerequisites, create a virtual environment, and install all dependencies.

```bash
# Make the script executable
chmod +x install.sh

# Run the script
./install.sh
```

After the script finishes, follow the final instructions it provides to run the application.

---
## (فارسی) نصب خودکار (توصیه شده)

برای یک نصب سریع و آسان، می‌توانید از اسکریپت نصب ارائه شده استفاده کنید. این اسکریپت به طور خودکار پیش‌نیازها را بررسی کرده، یک محیط مجازی ایجاد نموده و تمام نیازمندی‌ها را نصب می‌کند.

```bash
# اجرایی کردن اسکریپت
chmod +x install.sh

# اجرای اسکریپت
./install.sh
```

پس از پایان اجرای اسکریپت، دستورالعمل‌های نهایی که نمایش داده می‌شود را برای اجرای برنامه دنبال کنید.

---

## Manual Installation Guide

If you prefer to install the application manually, follow these steps.

### 1. Clone the Repository

First, clone the project repository to your local machine.

```bash
git clone <REPOSITORY_URL>
cd <PROJECT_FOLDER>
```

### 2. Create and Activate a Virtual Environment

It is highly recommended to use a virtual environment to manage project dependencies.

```bash
# Create the virtual environment
python3 -m venv venv

# Activate the virtual environment
# On Windows:
# venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

Install all the required Python packages using the `requirements.txt` file. This process may take a while as it will download the large AI model libraries.

```bash
pip install -r virtual_try_on/backend/requirements.txt
```

### 4. Run the Application

Once the dependencies are installed, you can start the Flask server.

```bash
python virtual_try_on/backend/app.py
```

The server will start, and it may take several minutes to download and load the AI models into memory for the first time. Please be patient.

### 5. Access the Web Interface

The application will automatically find a free port starting from `5000` and print the correct address to the console. Look for a message like this in your terminal:

```
Starting server on http://0.0.0.0:5001
Access the application at http://127.0.0.1:5001
```

Open your web browser and navigate to the address shown in the terminal (e.g., `http://127.0.0.1:5001`).

---
## (فارسی) راهنمای نصب قدم به قدم

### ۱. کلون کردن پروژه

ابتدا، پروژه را روی سیستم محلی خود کلون کنید.

```bash
git clone <REPOSITORY_URL>
cd <PROJECT_FOLDER>
```

### ۲. ایجاد و فعال‌سازی محیط مجازی

به شدت توصیه می‌شود که از یک محیط مجازی برای مدیریت پکیج‌های پروژه استفاده کنید.

```bash
# ایجاد محیط مجازی
python3 -m venv venv

# فعال‌سازی محیط مجازی
# در ویندوز:
# venv\Scripts\activate
# در macOS/Linux:
source venv/bin/activate
```

### ۳. نصب نیازمندی‌ها

تمام پکیج‌های پایتون مورد نیاز را با استفاده از فایل `requirements.txt` نصب کنید. این فرآیند ممکن است زمان‌بر باشد، زیرا کتابخانه‌های بزرگ مدل‌های هوش مصنوعی دانلود خواهند شد.

```bash
pip install -r virtual_try_on/backend/requirements.txt
```

### ۴. اجرای برنامه

پس از نصب نیازمندی‌ها، می‌توانید سرور Flask را اجرا کنید.

```bash
python virtual_try_on/backend/app.py
```

سرور شروع به کار خواهد کرد و ممکن است برای اولین بار چندین دقیقه طول بکشد تا مدل‌های هوش مصنوعی را دانلود و در حافظه بارگذاری کند. لطفاً صبور باشید.

### ۵. دسترسی به رابط کاربری وب

برنامه به طور خودکار یک پورت آزاد را از `5000` به بالا پیدا کرده و آدرس صحیح را در کنسول چاپ می‌کند. در ترمینال خود به دنبال پیامی مانند این باشید:

```
Starting server on http://0.0.0.0:5001
Access the application at http://127.0.0.1:5001
```

مرورگر وب خود را باز کرده و به آدرسی که در ترمینال نمایش داده شده است (مثلاً `http://127.0.0.1:5001`) بروید.
