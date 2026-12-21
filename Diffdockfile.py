import os
import streamlit as st
import requests


def _get_nvidia_api_key():
    try:
        secret_key = st.secrets.get("NVIDIA_API_KEY")
        if secret_key:
            return secret_key
    except Exception:
        pass
    return os.getenv("NVIDIA_API_KEY", "")


class DiffDockApp:
    def run(self):
        st.markdown("""
        # NVIDIA DiffDock App
        This app allows you to submit molecular docking jobs using NVIDIA's DiffDock.
        """)

        api_key = _get_nvidia_api_key()
        if not api_key:
            api_key = st.text_input(
                "NVIDIA NGC API Key",
                type="password",
                help="Set NVIDIA_API_KEY in deployment secrets/env vars, or enter a key here.",
            )

        # File upload for PDB and SDF files
        pdb_file = st.file_uploader("Upload PDB file", type=['pdb'])
        sdf_file = st.file_uploader("Upload SDF file", type=['sdf'])

        # User inputs for parameters
        poses = st.number_input("Number of Poses", min_value=1, value=10)
        divisions = st.number_input("Number of Divisions", min_value=1, value=5)
        steps = st.number_input("Number of Steps", min_value=1, value=100)
        trajectory = st.selectbox("Generate Trajectory?", options=["yes", "no"])

        if st.button('Run DiffDock'):
            if not api_key:
                st.error("NVIDIA API key is required. Configure NVIDIA_API_KEY in secrets or enter it above.")
            elif pdb_file and sdf_file:
                try:
                    with st.spinner("Submitting DiffDock job to NVIDIA API..."):
                        result = self.submit_diffdock_job(
                            api_key, pdb_file, sdf_file, poses, divisions, steps, trajectory
                        )
                    st.success('Job submitted successfully!')
                    st.json(result)
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.warning("Please upload both PDB and SDF files.")

    def submit_diffdock_job(self, api_key, pdb_file, sdf_file, poses, divisions, steps, trajectory):
        url = "https://health.api.nvidia.com/v1/biology/mit/diffdock"
        header_auth = f"Bearer {api_key}"

        pdb_asset_id = self._upload_asset(api_key, pdb_file)
        sdf_asset_id = self._upload_asset(api_key, sdf_file)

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

    def _upload_asset(self, api_key, input_file):
        assets_url = "https://api.nvcf.nvidia.com/v2/nvcf/assets"
        headers = {
            "Authorization": f"Bearer {api_key}",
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

        response = requests.put(asset_url, data=input_file.getvalue(), headers=s3_headers, timeout=300)
        response.raise_for_status()
        return asset_id
