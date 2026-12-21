import os
import tempfile
import streamlit as st
from rdkit import Chem
from rdkit.Chem import AllChem


class SMILESToSDFConverter:
    def convert_smiles_to_sdf(self, smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                st.error("Invalid SMILES string!")
                return None

            # Generate 3D coordinates for the molecule
            mol = Chem.AddHs(mol)
            AllChem.EmbedMolecule(mol)
            AllChem.UFFOptimizeMolecule(mol)

            # Write to an isolated temp file and return bytes
            with tempfile.TemporaryDirectory() as tmpdir:
                sdf_path = os.path.join(tmpdir, "output_molecule.sdf")
                writer = Chem.SDWriter(sdf_path)
                writer.write(mol)
                writer.close()
                with open(sdf_path, "rb") as f:
                    return f.read()

        except Exception as e:
            st.error(f"Error converting SMILES to SDF: {e}")
            return None

    def run(self):
        st.markdown("# SMILES to SDF Converter")
        st.write("This tool converts a SMILES string into an SDF file with 3D coordinates.")

        smiles_input = st.text_area("Enter SMILES string", height=100)

        if st.button("Convert to SDF"):
            if smiles_input:
                sdf_bytes = self.convert_smiles_to_sdf(smiles_input.strip())
                if sdf_bytes:
                    st.success("SMILES converted to SDF successfully!")
                    st.download_button(
                        label="Download SDF file",
                        data=sdf_bytes,
                        file_name="output_molecule.sdf",
                        mime="chemical/x-mdl-sdfile",
                    )
            else:
                st.error("Please enter a SMILES string.")
