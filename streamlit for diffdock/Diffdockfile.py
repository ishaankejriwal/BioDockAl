import streamlit as st
import requests

class DiffDockApp:
    def run(self):
        st.markdown("""
        # NVIDIA DiffDock App
        This app allows you to submit molecular docking jobs using NVIDIA's DiffDock.
        """)

        # File upload for PDB and SDF files
        pdb_file = st.file_uploader("Upload PDB file", type=['pdb'])
        sdf_file = st.file_uploader("Upload SDF file", type=['sdf'])

        # User inputs for parameters
        poses = st.number_input("Number of Poses", min_value=1, value=10)
        divisions = st.number_input("Number of Divisions", min_value=1, value=5)
        steps = st.number_input("Number of Steps", min_value=1, value=100)
        trajectory = st.selectbox("Generate Trajectory?", options=["yes", "no"])

        if st.button('Run DiffDock'):
            if pdb_file and sdf_file:
                try:
                    # Run the DiffDock job by calling the API
                    result = self.submit_diffdock_job(pdb_file, sdf_file, poses, divisions, steps, trajectory)
                    st.success('Job submitted successfully!')
                    st.json(result)  # Display the result as JSON
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.warning("Please upload both PDB and SDF files.")

    def submit_diffdock_job(self, pdb_file, sdf_file, poses, divisions, steps, trajectory):
        # Assuming we have the same authentication and API setup as earlier
        url = "https://health.api.nvidia.com/v1/biology/mit/diffdock"
        header_auth = "Bearer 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"

        # Upload PDB and SDF files to the server (same process as before)
        pdb_asset_id = self._upload_asset(pdb_file)
        sdf_asset_id = self._upload_asset(sdf_file)

        payload = {
            "pdb_asset_id": pdb_asset_id,
            "sdf_asset_id": sdf_asset_id,
            "poses": poses,
            "divisions": divisions,
            "steps": steps,
            "trajectory": trajectory,
        }

        headers = {
            "Authorization": header_auth,
            "Content-Type": "application/json",
        }

        response = requests.post(url, headers=headers, json=payload, timeout=300)
        response.raise_for_status()
        return response.json()

    def _upload_asset(self, input_file):
        # Implement the file upload logic as before
        assets_url = "https://api.nvcf.nvidia.com/v2/nvcf/assets"
        headers = {
            "Authorization": "Bearer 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",
            "Content-Type": "application/json",
            "accept": "application/json",
        }
        s3_headers = {
            "x-amz-meta-nvcf-asset-description": "diffdock-file",
            "content-type": "text/plain",
        }
        payload = {
            "contentType": "text/plain",
            "description": "diffdock-file",
        }

        response = requests.post(assets_url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()

        asset_url = response.json()["uploadUrl"]
        asset_id = response.json()["assetId"]

        # Upload the file
        response = requests.put(asset_url, data=input_file.read(), headers=s3_headers, timeout=300)
        response.raise_for_status()
        return asset_id
