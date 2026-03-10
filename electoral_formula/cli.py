import argparse
import sys

sys.path.append('..')

def main():
    parser = argparse.ArgumentParser()
    # parser.add_argument("-c", "--create", type=str)
    parser.add_argument("-cs", "--create-slurm", type=str)
    args = parser.parse_args()

    if args.create_slurm is not None:
        from cluster.slurmhandler import SlurmHandler
        sh = SlurmHandler(args.create_slurm, is_local=False)
        sh.create_slurm()
    else:
        raise ValueError

if __name__ == "__main__":
    main()