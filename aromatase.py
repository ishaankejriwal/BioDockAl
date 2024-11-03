import streamlit as st
import pandas as pd
from PIL import Image
import os
import base64
import pickle
from padelpy import padeldescriptor
from rdkit import Chem
from rdkit.Chem import Descriptors, Draw, AllChem
import py3Dmol
from rdkit import DataStructs
import matplotlib.pyplot as plt

class AromataseApp:
    def desc_calc(self):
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
    
    def calculate_lipinski(self, smiles):
        mol = Chem.MolFromSmiles(smiles)
        mw = Descriptors.MolWt(mol)
        logp = Descriptors.MolLogP(mol)
        h_donors = Descriptors.NumHDonors(mol)
        h_acceptors = Descriptors.NumHAcceptors(mol)
        return mw, logp, h_donors, h_acceptors

    def lipinski_table(self, smiles_list):
        lipinski_data = []
        for smiles in smiles_list:
            mw, logp, h_donors, h_acceptors = self.calculate_lipinski(smiles)
            lipinski_data.append([smiles, mw, logp, h_donors, h_acceptors])
        
        lipinski_df = pd.DataFrame(lipinski_data, columns=['SMILES', 'Molecular Weight', 'LogP', 'H Donors', 'H Acceptors'])
        return lipinski_df

    def highlight_lipinski_violations(self, df):
        def highlight(row):
            if row['Molecular Weight'] > 500 or row['LogP'] > 5 or row['H Donors'] > 5 or row['H Acceptors'] > 10:
                return ['background-color: red']*len(row)
            return ['']*len(row)

    def filedownload(self, df):
        csv = df.to_csv(index=False)
        b64 = base64.b64encode(csv.encode()).decode()
        href = f'<a href="data:file/csv;base64,{b64}" download="prediction.csv">Download Predictions</a>'
        return href

    def build_model(self, input_data):
        load_model = pickle.load(open('aromatase_files/aromatase_model.pkl', 'rb'))
        prediction = load_model.predict(input_data)
        st.header('**Prediction output**')
        prediction_output = pd.Series(prediction, name='pIC50')
        molecule_name = pd.Series(self.load_data[1], name='molecule_name')
        df = pd.concat([molecule_name, prediction_output], axis=1)
        st.write(df)
        st.markdown(self.filedownload(df), unsafe_allow_html=True)
        self.plot_predicted_pIC50(prediction_output)

    def plot_predicted_pIC50(self, predictions):
        plt.figure()
        plt.hist(predictions, bins=10, color='skyblue', edgecolor='black')
        plt.title('Distribution of Predicted pIC50 Values')
        plt.xlabel('pIC50')
        plt.ylabel('Frequency')
        st.pyplot(plt)

    def visualize_fingerprint(self, smiles):
        mol = Chem.MolFromSmiles(smiles)
        fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
        fp_bits = list(fp.GetOnBits())
        st.write(f"Molecule Fingerprint (On Bits): {fp_bits}")


    def run(self):
        st.markdown("""
        # Bioactivity Prediction App (Aromatase)

        This app allows you to predict the bioactivity towards inhibiting the `Aromatase` enzyme. `Aromatase` is a drug target for Alzheimer's disease.
        """)

        with st.sidebar.header('1. Upload your CSV data'):
            uploaded_file = st.sidebar.file_uploader("Upload your input file", type=['txt'])
            st.sidebar.markdown("""
            [Example input file](https://raw.githubusercontent.com/dataprofessor/bioactivity-prediction-app/main/example_acetylcholinesterase.txt)
            """)

        if st.sidebar.button('Predict'):
            self.load_data = pd.read_table(uploaded_file, sep=' ', header=None)
            self.load_data.to_csv('molecule.smi', sep='\t', header=False, index=False)

            st.header('**Original input data**')
            st.write(self.load_data)

            with st.spinner("Calculating descriptors..."):
                self.desc_calc()

            st.header("**Lipinski's Rule of Five Descriptors**")
            smiles_list = self.load_data[0].tolist()
            lipinski_df = self.lipinski_table(smiles_list)
            st.write(lipinski_df)
            
            st.header('**Calculated molecular descriptors**')
            desc = pd.read_csv('aromatase_descriptors_output1.csv')
            st.write(desc)
            st.write(desc.shape)

            st.header('**Subset of descriptors from previously built models**')
            Xlist = list(pd.read_csv('aromatase_files/Aromatase_descriptor_list.csv').columns)
            desc_subset = desc[Xlist]
            st.write(desc_subset)
            st.write(desc_subset.shape)

            self.build_model(desc_subset)

            # Visualize fingerprints for each SMILES
            st.header("**Molecule Fingerprint Visualization**")
            for smiles in smiles_list:
                self.visualize_fingerprint(smiles)
        else:
            st.info('Upload input data in the sidebar to start!')
