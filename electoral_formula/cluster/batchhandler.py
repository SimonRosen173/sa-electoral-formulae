import argparse
import json
import os
import subprocess

import sys

sys.path.append('..')

from electoral_formula.utils import join_paths, create_or_clear_folder

PATH_SEP = os.path.sep
BASE_PATH_ARR = os.path.abspath(__file__).split(PATH_SEP)[:-2]

BASE_PATH = os.path.normpath(PATH_SEP.join(BASE_PATH_ARR))
BATS_FOLDER = join_paths([BASE_PATH, "cluster", "bats"])

API_PATH = join_paths([BASE_PATH, "api.py"])


class BatHandler:
    def __init__(self, config_path, is_local=False):
        # Load config
        config_path = join_paths([BASE_PATH, "configs", config_path])
        self.config_path = config_path
        with open(config_path, "r") as f:
            self.config = json.load(f)

    def create_bat(self):
        cluster_config = self.config["cluster"]
        job_name = self.config["cluster"]["job_name"]

        # create_or_clear_folder(f"data\\{job_name}")


        bat_str = f"Running for {job_name}\n@echo off\n"
        # bat_str += f'if not exist "data\\{job_name}" mkdir data\\{job_name}'

        ################
        # RUN COMMANDS #
        ################
        n_batches = self.config["exp"]["n_batches"]
        exp_config = self.config["exp"]
        exp_type = exp_config["type"]
        if exp_type == "incr_votes":
            start_perc = exp_config["start_perc"]
            end_perc = exp_config["end_perc"]
            perc_step = (end_perc - start_perc)/n_batches
            curr_start_perc = start_perc
            curr_end_perc = start_perc + perc_step
            # print(perc_step)
        else:
            start_perc = None
            end_perc = None
            curr_start_perc = None
            curr_end_perc = None
            perc_step = None

        assert n_batches <= self.config["cluster"]["max_parallel_repeats"]
        run_commands = ""
        for curr_batch in range(n_batches):
            curr_run_command = f"python api.py --run {self.config_path} " \
                               f"--folder data\\{job_name}\\run_{curr_batch} -bn {curr_batch}"

            if exp_type == "incr_votes":
                curr_run_command += f" -sp {curr_start_perc} -ep {curr_end_perc}"

            run_commands += (f'start "Script {curr_batch}" cmd /k ' +
                             f'"cd /d {BASE_PATH} && echo %cd% && conda activate elec && ' + curr_run_command + '"' + "\n")

            if exp_type == "incr_votes":
                curr_start_perc += perc_step
                if curr_batch == n_batches - 2:
                    curr_end_perc = end_perc
                else:
                    curr_end_perc = curr_start_perc + perc_step


        bat_str += "\n" + run_commands
        # slurm_str = slurm_str.replace("{run_commands}", run_commands)
        ################

        ###################
        # FINISH COMMANDS #
        ###################
        # finish_commands = f"python {API_PATH} --join data\\{job_name} --n-batches {n_batches} --formulae amend_orig"
        finish_commands = f""

        bat_str += finish_commands + "\n"
        ###################

        slurm_path = join_paths([BATS_FOLDER, f"job_{job_name}.bat"])
        with open(slurm_path, "w") as f:
            f.write(bat_str)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--create", type=str)
    args = parser.parse_args()

    print(f">>> Creating bat for {args.create}")
    bh = BatHandler(args.create, is_local=True)
    bh.create_bat()
