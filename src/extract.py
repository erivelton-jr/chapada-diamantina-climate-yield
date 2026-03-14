import os
import requests
from config.settings import chapada_cities, DADOS_CLIMATICOS_URL
import logging


#FOLDERS TO STORE DATA
raw_climate_folder = "data/raw/climate"
raw_crop_yield_folder = "data/raw/crop_yield"

extracted_climate_dir = "data/extracted/climate_extracted"
selected_climate_dir = "data/raw/extracted/climate_selected"


def download_climate_data(urls=DADOS_CLIMATICOS_URL, path=raw_climate_folder):
    '''
    Downloads climate data files from URLs to a specified download directory.
    Args:
        urls (dict): A dictionary where keys are years and values are corresponding URLs to download.
        path (str): The directory where the downloaded files will be stored.
    Returns:
        None
    '''

    # Create the download directory if it doesn't exist
    os.makedirs(path, exist_ok=True)
    
    # Download each file from the provided URLs
    for year, url in urls.items():
        local_filename = os.path.join(path, f"{year}.zip")

        # Check if the file already exists to avoid redundant downloads
        if os.path.exists(local_filename):
            logging.info(f"File {local_filename} already exists. Skipping download.")

            continue
        
        # Download the file and handle potential exceptions
        try:
            logging.info(f"Downloading year {year}...")
            response = requests.get(url, stream=True, timeout=60)
            response.raise_for_status()  # Check if the request was successful

            with open(local_filename, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
            logging.info(f"Downloaded {local_filename}")
           
        except requests.RequestException as e:
            logging.error(f"An error occurred while downloading {local_filename}: {e}")


def extract_climate_files(data_dir=raw_climate_folder, extract_dir=extracted_climate_dir):
    ''''
    Extracts climate data files from a specified directory to a target extraction directory.
    Args:
        data_dir (str): The directory containing the compressed files to be extracted.
        extract_dir (str): The directory where the extracted files will be stored.
    Returns:
        None
    '''
    import zipfile

    os.makedirs(extract_dir, exist_ok=True)  # Create the extraction directory if it doesn't exist

    # Iterate through each file in the data directory
    for filename in os.listdir(data_dir):
            
        # Check if the file is a zip file and extract it
        if filename.endswith('.zip'):
            file_path = os.path.join(data_dir, filename)
            destination_folder = os.path.join(extract_dir, filename.split('.')[0])

            os.makedirs(destination_folder, exist_ok=True)  # Create the destination folder if it doesn't exist

            if os.listdir(destination_folder):
                logging.info(f"Files already extracted in {destination_folder}. Skipping extraction.")
                continue
            
            try:
                # Extract the zip file to the destination folder
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    zip_ref.extractall(destination_folder)
                    
                logging.info(f"Extracted {file_path} to {destination_folder}")

            except Exception as e:
                logging.error(f"An error occurred while extracting {file_path}: {e}")


def select_chapada_cities(data_dir=extracted_climate_dir, chapada_cities=chapada_cities, selected_data_dir=raw_crop_yield_folder):
    '''
    Selects climate data files for specific cities in the Chapada Diamantina region.
    Args:
        data_dir (str): The directory containing the extracted climate data files.
        chapada_cities (dict): A dictionary mapping city names to their corresponding codes.
        selected_data_dir (str): The directory where the selected files will be stored.
    Returns:
        None
    '''
    os.makedirs(selected_data_dir, exist_ok=True)  # Create the selected data directory if it doesn't exist

    # Walk through the extracted files and select those that correspond to the specified cities
    for root, _, files in os.walk(data_dir):
        for filename in files:
            file = filename.upper()  # Convert filename to uppercase for case-insensitive comparison

            # Check if the file is a CSV file and contains the name of any of the specified cities
            if file.endswith('.CSV'):
                logging.info(f"Processing file {file}...")

                for city in chapada_cities.keys():
                    logging.info(f"Checking file {file} for city {city}...")

                    if city in file.upper():
                        source_file = os.path.join(root, file)
                        destination_file = os.path.join(selected_data_dir, file)

                        try:
                            # Copy the selected file to the destination directory
                            with open(source_file, 'rb') as src, open(destination_file, 'wb') as dst:
                                dst.write(src.read())
                                logging.info(f"Selected {file} for city {city}")
                        
                        except Exception as e:
                            logging.error(f"Error processing file {file}: {e}")


def extract_crop_yield_data(crop_yield_data_dir=raw_crop_yield_folder, chapada_cities=chapada_cities):
    '''
    Extracts crop yield data for specific cities in the Chapada Diamantina region from the SIDRA API and saves it as a CSV file.
    Args:
        crop_yield_data_dir (str): The directory where the extracted crop yield data will be stored.
        chapada_cities (dict): A dictionary mapping city names to their corresponding codes.
    Returns:

    '''   
    from time import sleep
    import pandas as pd

    # Split the municipality codes into chunks to avoid request errors
    MUN_COD = chapada_cities.values()
    chunk_size = 10
    city_chunks = [list(MUN_COD)[i:i + chunk_size] for i in range(0, len(MUN_COD), chunk_size)]

    # Set up parameters for the SIDRA API request
    base_url = 'https://servicodados.ibge.gov.br/api/v3/agregados/'
    tabela = 5457
    periodos = '2014|2015|2016|2017|2018|2019|2020|2021|2022|2023|2024'
    variaveis = '8331|216|214|112|215'
    classificacao = '782[40129,40092,45982,40329,40130,40099,40100,40101,40102,40103,40131,40136,40104,40105,40137,40468,40138,40139,40140,40141,40330,40106,40331,40142,40143,40107,40108,40109,40144,40145,40146,40147,40110,40111,40112,40148,40113,40114,40149,40150,40115,40151,40152,40116,40260,40117,40261,40118,40119,40262,40263,40264,40120,40121,40122,40265,40266,40267,40268,40123,40270,40124,40125,40271,40126,40127,40128,40272,40273,40274]'

    # Colect data for each chunk of municipality codes and store it in a list
    all_data = []
    for i, chunk in enumerate(city_chunks):
        # Join the municipality codes in the chunk into a string for the API request
        localidades = ','.join(str(cod) for cod in chunk)
        url = f'{base_url}/{tabela}/periodos/{periodos}/variaveis/{variaveis}?localidades=N6[{localidades}]&classificacao={classificacao}'
        
        # Make the API request and process the response
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()

            # Iterate through the data to extract the relevant information for each variable, category, municipality, year, and value
            for vars in data:
                variavel = vars['variavel']
                unidade = vars['unidade']

                # Extract the category information from the 'classificacoes' field
                for resultados in vars['resultados']:
                    categoria = resultados['classificacoes'][0]['categoria']

                    # Extract the locality and value information from the 'series' field
                    for categoria_id, produto_nome in categoria.items():
                        for serie in resultados['series']:
                            localidade = serie['localidade']
                            nome_municipio = localidade['nome']
                            id_municipio = localidade['id']

                            for ano, valor in serie['serie'].items():
                                ano = ano
                                if "-" in valor:
                                    valor = float(valor.replace("-", "0"))
                                elif ".." or "..." in valor:
                                    valor = None

                                all_data.append({
                                    'variavel': variavel,
                                    'unidade': unidade,
                                    'categoria': produto_nome,
                                    'municipio': nome_municipio,
                                    'id_municipio': id_municipio,
                                    'ano': int(ano),
                                    'valor': valor
                                })
                sleep(1) # Add a delay between requests to avoid overwhelming the API and prevent request errors
        else:
            logging.error(f"Erro na requisição para o chunk {i+1}: {response.status_code}")

    logging.info(f"Coleta de dados concluída. Total de registros coletados: {len(all_data)}")
    
    os.makedirs(crop_yield_data_dir, exist_ok=True)  # Create the directory for crop yield data if it doesn't exist

    # Convert the collected data into a DataFrame and save it as a CSV file
    df = pd.DataFrame(all_data)

    output_file = os.path.join(crop_yield_data_dir, 'crop_yield_data.csv')
    df.to_csv(output_file, index=False)
    logging.info(f"Dados de produção agrícola salvos em {output_file}")
