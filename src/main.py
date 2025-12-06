from src.extract import download_files, extract_files, select_chapada_cities, extract_crop_yield_data
from config.settings import DADOS_CLIMATICOS_URL, chapada_cities

if __name__ == "__main__":
    download_files()
    extract_files()
    select_chapada_cities()
    extract_crop_yield_data()

