from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="quantum-particle-simulator",
    version="0.1.0",
    author="QPS Developer",
    author_email="dev@qps.com",
    description="GPU-accelerated quantum particle simulator",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/QPS",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Physics",
    ],
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "scipy>=1.7.0",
        "torch>=2.0.0",
        "matplotlib>=3.5.0",
        "plotly>=5.0.0",
        "ipywidgets>=8.0.0",
        "imageio>=2.25.0",
        "h5py>=3.7.0",
    ],
    extras_require={
        "dev": ["pytest>=7.2.0", "black>=22.0.0", "flake8>=5.0.0"],
        "viz": ["pyvista>=0.38.0", "streamlit>=1.20.0"],
    },
)

