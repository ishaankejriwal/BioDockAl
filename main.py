import warnings
import streamlit as st
from aromatase import AromataseApp
from APK import APKApp
from Diffdockfile import DiffDockApp
from home_page import home_page
from science import science
from chemical_generation import SMILESViewer
from smilestosdf import SMILESToSDFConverter
from streamlitdiffdock import DockingVisualizerApp

warnings.simplefilter(action="ignore", category=FutureWarning)


class MultiApp:
    def __init__(self):
        self.apps = []

    def add_app(self, title, func):
        self.apps.append({"title": title, "function": func})

    def run(self):
        st.set_page_config(page_title="BioDockAI - Bioactivity Prediction", layout="wide")

        st.sidebar.markdown("## Main Menu")
        app = st.sidebar.selectbox(
            "Select Page", self.apps, format_func=lambda app: app["title"]
        )
        st.sidebar.markdown("---")
        app["function"]()


app = MultiApp()

app.add_app("Home Page", home_page)
app.add_app("Breakdown", science)
app.add_app("3D Visualization and pIC50 Prediction", SMILESViewer().run)
app.add_app("Bioactivity Prediction App (Aromatase)", AromataseApp().run)
app.add_app("Bioactivity Prediction App (APK)", APKApp().run)
app.add_app("SMILES to SDF Converter", SMILESToSDFConverter().run)
app.add_app("NVIDIA DiffDock App", DiffDockApp().run)
app.add_app("3D Docking Pose Viewer (Demo)", DockingVisualizerApp().run)

app.run()
