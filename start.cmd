@echo off
chcp 65001 > nul
echo Starting 01_HousePrices_REG on port 8501...
cd /d "C:\Users\Yusuf\Veri Bilimi Projeleri\Homework\KagglePro_v2\01_HousePrices_REG"
streamlit run streamlit_app.py --server.port=8501 --server.headless false
pause
