*******
Docker driver installation guide
*******

Requirements
============

* Docker Engine

Install
=======

Please refer to the `Virtual environment`_ documentation for installation best
practices. If not using a virtual environment, please consider passing the
widely recommended `'--user' flag`_ when invoking ``pip``.

.. _Virtual environment: https://virtualenv.pypa.io/en/latest/
.. _'--user' flag: https://packaging.python.org/tutorials/installing-packages/#installing-to-the-user-site

.. code-block:: bash

    $ python3 -m pip install -r molecule/requirements.txt

The requirements file installs molecule, the Docker plugin, ansible-lint,
pytest, and pytest-testinfra. Tests run via the testinfra verifier; there
is no separate verify playbook.
