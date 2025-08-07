import riverjoin_py as rj


# Test the initialization of the setup_project
def test_initialization():
    gpkg = rj.setup_project()
    print("setup_project initialized successfully.")
