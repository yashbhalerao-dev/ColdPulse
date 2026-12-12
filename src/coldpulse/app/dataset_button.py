"""One shared 'download the dataset' control for every page that needs data (Streamlit Cloud has no data/ folder)."""
import streamlit as st

from coldpulse.config import repo_root
import coldpulse.data.download as _download

FILES = ["Raw.zip", "experiment_actions.csv"]


def dataset_download_button(key: str) -> None:
    """Show the download button; on success rerun the page so it picks up the data."""
    st.caption("About 5 MB from Zenodo (10.5281/zenodo.15130001), md5-verified, stored only on this machine or server.")
    if st.button("Download dataset from Zenodo (md5-verified)", key=key):
        try:
            with st.spinner("Downloading and extracting (about a minute)"):
                _download.download_dataset(repo_root() / "data" / "raw", FILES)
        except Exception as err:
            st.error(f"Download failed: {err}")
        else:
            st.rerun()
