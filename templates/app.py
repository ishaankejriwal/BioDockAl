from flask import Flask, render_template, request
import pandas as pd
from PIL import Image
import os
import base64
import pickle
from padelpy import padeldescriptor

app = Flask(__name__)

# Molecular descriptor calculator for Aromatase
def desc_calc_aromatase():
    input_dir = 'molecule.smi'
    output_file = 'aromatase_descriptors_output1.csv'
    descriptors_xml = 'assets/PubchemFingerprinter.xml'

    padeldescriptor(
        removesalt=True,
        standardizenitro=True,
        fingerprints=True,
        mol_dir=input_dir,
        d_file=output_file,
        descriptortypes=descriptors_xml,
        headless=True,
    )

    if os.path.exists(output_file):
        os.remove('molecule.smi')
    else:
        print("Error: descriptors_output.csv not created")

# Molecular descriptor calculator for Anaplastic Lymphoma Kinase
def desc_calc_lymphoma():
    input_dir = 'molecule.smi'
    output_file = 'Anaplastic_Lymphoma_Kinase_descriptors_calculated_output.csv'
    descriptors_xml = 'assets/PubchemFingerprinter.xml'

    padeldescriptor(
        removesalt=True,
        standardizenitro=True,
        fingerprints=True,
        mol_dir=input_dir,
        d_file=output_file,
        descriptortypes=descriptors_xml,
        headless=True,
    )

    if os.path.exists(output_file):
        os.remove('molecule.smi')
    else:
        print("Error: descriptors_output.csv not created")

# File download
def filedownload(df):
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="prediction.csv">Download Predictions</a>'
    return href

# Model building for Aromatase
def build_model_aromatase(input_data):
    load_model = pickle.load(open('aromatase_files/aromatase_model.pkl', 'rb'))
    prediction = load_model.predict(input_data)
    prediction_output = pd.Series(prediction, name='pIC50')
    molecule_name = pd.Series(load_data[1], name='molecule_name')
    df = pd.concat([molecule_name, prediction_output], axis=1)
    return df

# Model building for Anaplastic Lymphoma Kinase
def build_model_lymphoma(input_data):
    load_model = pickle.load(open('APK_files/Anaplastic_Lymphoma_Kinase_model.pkl', 'rb'))
    prediction = load_model.predict(input_data)
    prediction_output = pd.Series(prediction, name='pIC50')
    molecule_name = pd.Series(load_data[1], name='molecule_name')
    df = pd.concat([molecule_name, prediction_output], axis=1)
    return df

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/aromatase', methods=['GET', 'POST'])
def aromatase():
    prediction_results = None
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('aromatase.html', error='No file part')
        file = request.files['file']
        if file.filename == '':
            return render_template('aromatase.html', error='No selected file')

        if file:
            global load_data
            load_data = pd.read_table(file, sep=' ', header=None)
            load_data.to_csv('molecule.smi', sep='\t', header=False, index=False)
            desc_calc_aromatase()

            desc = pd.read_csv('aromatase_descriptors_output1.csv')
            Xlist = list(pd.read_csv('aromatase_files/Aromatase_descriptor_list.csv').columns)
            desc_subset = desc[Xlist]
            df = build_model_aromatase(desc_subset)
            prediction_results = df.to_html(classes='data', header="true")
            download_link = filedownload(df)
            return render_template('aromatase.html', tables=prediction_results, download_link=download_link)
    return render_template('aromatase.html')

@app.route('/lymphoma', methods=['GET', 'POST'])
def lymphoma():
    prediction_results = None
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('lymphoma.html', error='No file part')
        file = request.files['file']
        if file.filename == '':
            return render_template('lymphoma.html', error='No selected file')

        if file:
            global load_data
            load_data = pd.read_table(file, sep=' ', header=None)
            load_data.to_csv('molecule.smi', sep='\t', header=False, index=False)
            desc_calc_lymphoma()

            desc = pd.read_csv('Anaplastic_Lymphoma_Kinase_descriptors_calculated_output.csv')
            Xlist = list(pd.read_csv('APK_files/Anaplastic_Lymphoma_Kinase_descriptor_list.csv').columns)
            desc_subset = desc[Xlist]
            df = build_model_lymphoma(desc_subset)
            prediction_results = df.to_html(classes='data', header="true")
            download_link = filedownload(df)
            return render_template('lymphoma.html', tables=prediction_results, download_link=download_link)
    return render_template('lymphoma.html')

if __name__ == '__main__':
    app.run(debug=True)
