#!/usr/bin/env python3
"""
Setup script for Reciva Radio Preset Management CLI.
"""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='reciva-cli',
    version='1.0.0',
    description='CLI tool to manage presets on Reciva radios with Sharpfin',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Reciva Community',
    url='https://github.com/jisotalo/reciva-radio-patching',
    license='MIT',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'reciva-cli=reciva_cli:main',
        ],
    },
    install_requires=[
        'requests>=2.28.0',
        'beautifulsoup4>=4.11.0',
        'python-dotenv>=0.20.0',
    ],
    python_requires='>=3.7',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Environment :: Console',
        'Intended Audience :: End Users/Desktop',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Topic :: Multimedia :: Sound/Audio',
    ],
    keywords='reciva radio sharpfin internet-radio preset management',
)
