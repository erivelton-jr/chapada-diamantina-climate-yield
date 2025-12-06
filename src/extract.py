import os.path
import requests
from config.settings import chapada_cities, DADOS_CLIMATICOS_URL

download_dir = os.path.join('data', 'raw', 'climate')
extracted_dir = os.path.join('data', 'raw', 'extracted', 'climate')
selected_data_dir = os.path.join('data', 'raw', 'extracted', 'selected')
crop_yield_data_dir = os.path.join('data', 'raw', 'crop_yield')

def download_files(urls=DADOS_CLIMATICOS_URL, download_dir=download_dir):
    try:        
        if not os.path.exists(download_dir):
            os.makedirs(download_dir)

        for year, url in urls.items():
            local_filename = os.path.join(download_dir, f"{year}.zip")
            if not os.path.exists(local_filename):
                print(f"Downloading {url}...")
                response = requests.get(url, stream=True)
                with open(local_filename, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"Downloaded {local_filename}")
            else:
                print(f"File {local_filename} already exists. Skipping download.")
    except Exception as e:
        print(f"An error occurred: {e}")

def extract_files(download_dir=download_dir, extracted_dir=extracted_dir):
    import zipfile

    try:
        for filename in os.listdir(download_dir):
            if filename.endswith('.zip'):
                file_path = os.path.join(download_dir, filename)
                destination_folder = os.path.join(extracted_dir, filename.split('.')[0])
                if not os.path.exists(destination_folder):
                    os.makedirs(destination_folder)
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    if os.path.exists(destination_folder) and os.listdir(destination_folder):
                        print(f"Files already extracted in {destination_folder}. Skipping extraction.")
                    else:
                        zip_ref.extractall(destination_folder)
                print(f"Extracted {file_path}")
    except Exception as e:
        print(f"An error occurred during extraction: {e}")


def select_chapada_cities(data_dir=extracted_dir, chapada_cities=chapada_cities):
    if not os.path.exists(selected_data_dir):
        os.makedirs(selected_data_dir)

    for root, _, files in os.walk(data_dir):
        for file in files:
            if file.endswith('.CSV') or file.endswith('.csv'):
                print(f"Processing file {file}...")
                for city in chapada_cities.keys():
                    print(f"Checking file {file} for city {city}...")
                    if city in file.upper():
                        source_file = os.path.join(root, file)
                        destination_file = os.path.join(selected_data_dir, file)
                        try:
                            with open(source_file, 'rb') as src, open(destination_file, 'wb') as dst:
                                dst.write(src.read())
                                print(f"Selected {file} for city {city}")
                        except Exception as e:
                            print(f"Error processing file {file}: {e}")


def extract_crop_yield_data(crop_yield_data_dir=crop_yield_data_dir, chapada_cities=chapada_cities):    
    from time import sleep
    import pandas as pd

    # Dividir os códigos dos municípios em chunks para evitar erro na requisição
    MUN_COD = chapada_cities.values()
    chunk_size = 10
    city_chunks = [list(MUN_COD)[i:i + chunk_size] for i in range(0, len(MUN_COD), chunk_size)]

    # Configurações da requisição
    base_url = 'https://servicodados.ibge.gov.br/api/v3/agregados/'
    tabela = 5457
    periodos = '2014|2015|2016|2017|2018|2019|2020|2021|2022|2023|2024'
    variaveis = '8331|216|214|112|215'
    classificacao = '782[40129,40092,45982,40329,40130,40099,40100,40101,40102,40103,40131,40136,40104,40105,40137,40468,40138,40139,40140,40141,40330,40106,40331,40142,40143,40107,40108,40109,40144,40145,40146,40147,40110,40111,40112,40148,40113,40114,40149,40150,40115,40151,40152,40116,40260,40117,40261,40118,40119,40262,40263,40264,40120,40121,40122,40265,40266,40267,40268,40123,40270,40124,40125,40271,40126,40127,40128,40272,40273,40274]'

    # Coleta de dados SIDRA
    all_data = []
    for i, chunk in enumerate(city_chunks):
        localidades = ','.join(str(cod) for cod in chunk)
        url = f'{base_url}/{tabela}/periodos/{periodos}/variaveis/{variaveis}?localidades=N6[{localidades}]&classificacao={classificacao}'
        
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()

            for vars in data:
                variavel = vars['variavel']
                for resultados in vars['resultados']:
                    categoria = resultados['classificacoes'][0]['categoria']
                    for categoria_id, produto_nome in categoria.items():
                        for serie in resultados['series']:
                            localidade = serie['localidade']
                            nome_municipio = localidade['nome']
                            id_municipio = localidade['id']

                            for ano, valor in serie['serie'].items():
                                ano = ano
                                valor = None if valor in ['-', '...'] else float(valor)

                                all_data.append({
                                    'variavel': variavel,
                                    'categoria': produto_nome,
                                    'municipio': nome_municipio,
                                    'id_municipio': id_municipio,
                                    'ano': int(ano),
                                    'valor': valor
                                })
                sleep(1) # Aguardar 1 segundo entre as requisições para evitar sobrecarga no servidor
        else:
            print(f"Erro na requisição para o chunk {i+1}: {response.status_code}")

    print("Coleta de dados SIDRA concluido.")
    # Converter para DataFrame e salvar em CSV
    if not os.path.exists(crop_yield_data_dir):
        os.makedirs(crop_yield_data_dir)

    df = pd.DataFrame(all_data)
    output_file = df.to_csv(os.path.join(crop_yield_data_dir, 'crop_yield_data.csv'), index=False)
    print(f"Dados de produtividade agrícola salvos em {output_file}")


if __name__ == "__main__":
    download_files()
    extract_files()
    select_chapada_cities()
    extract_crop_yield_data()

