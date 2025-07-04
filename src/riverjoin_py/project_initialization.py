import os

#Creating a empty directory structure to store intermidiate GeoPackage files 
class setup_project:
    """
    Creates <base>/RiverJoin/output_gpkg/ next to this script (or in cwd if __file__ is undefined),
    and ensures placeholder GeoPackage files exist there:
      - TempPoints.gpkg
      - TempReaches.gpkg
      - TempReachesBuffers.gpkg
      - TempReachesPointsPerp.gpkg
      - FinalReaches.gpkg
      - FinalReachesWithJoinedCommonID.gpkg

    Returns a dict mapping each filename to its full path.
    """
    def __init__(self):
        # Determine base directory: script folder if running as a file, else cwd
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
        except NameError:
            script_dir = os.getcwd()

        # Build our output base directory under "output"
        self.base_dir = os.path.join(script_dir, "RiverJoin", "output")
        os.makedirs(self.base_dir, exist_ok=True)

        # Define the GeoPackage filenames
        self.gpkg_names = [
            "TempPoints.gpkg",
            "TempReaches.gpkg",
            "TempReachesBuffers.gpkg",
            "TempReachesPointsPerp.gpkg",
            "FinalReaches.gpkg",
            "FinalReaches_JoinedCommonID.gpkg",
        ]

        # Ensure each file’s parent directory exists (all under base_dir)
        self.paths = {}
        for name in self.gpkg_names:
            full_path = os.path.join(self.base_dir, name)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)   # base_dir already exists, but safe to call again
            print(f"Ensured existence of directory: {full_path}")
            self.paths[name] = full_path
            
        self.output_point_gpkg              = self.paths["TempPoints.gpkg"]
        self.output_reach_gpkg              = self.paths["TempReaches.gpkg"]
        self.output_reach_buffer_gpkg       = self.paths["TempReachesBuffers.gpkg"]
        self.output_reach_point_perp_gpkg   = self.paths["TempReachesPointsPerp.gpkg"]
        self.output_final_reach_gpkg        = self.paths["FinalReaches.gpkg"]
        self.output_final_reach_joined_gpkg = self.paths["FinalReaches_JoinedCommonID.gpkg"]

