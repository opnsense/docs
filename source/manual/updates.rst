=======
Updates
=======

OPNsense follows a six-month major release cycle for both the Community
Edition and the Business Edition, with different release schedules:

* Community Edition: January and July, with minor updates approximately
  every two weeks.
* Business Edition: April and October, with a more conservative update
  schedule based on matured Community Edition releases.

The major release version number consists of the year and month of
release (e.g. 26.7 for the Community Edition or 26.10 for the Business
Edition). Minor updates add a third number (e.g. 26.7.3).

Each major release supersedes the previous major release of the
respective edition. Previous release series reach end-of-life (EOL)
and no longer receive regular security updates or bug fixes.

.. important::

   To continue receiving security updates, make sure to upgrade to
   the latest major release of your respective edition.

For an overview of releases and their associated changes, see
:doc:`../releases`.


---------------
Update settings
---------------

By navigating to :menuselection:`System --> Firmware --> Settings`, you can influence the firmware update settings:

* **Firmware Mirror:** this influences where OPNsense tries to get its updates from. If you have trouble updating or searching for updates, or if your current mirror is running slowly, you can change it here.
* **Release Type:** this switches between the regular fortnightly schedule of tested releases (Production) or the newest, not fully tested code (Development). **Please leave this setting on "Production", unless you fully understand the implications of switching.**

.. Tip::
    The settings page is also the place where you can run audits which help in debugging common connectivity issues.
    Just press "Run an audit" and choose "Connectivity" from the list if you encounter issues with the remote
    server.

-------------
Minor updates
-------------

Updates can be installed from the web interface by going to :menuselection:`System --> Firmware --> Status`.
On this page, you can click **Check for updates** to search for updates.
If they are available, a button will appear asking to install them.

--------------
Major Upgrades
--------------

Major upgrades are recommended to be done via a VGA display or serial console so you can see what is going on.

.. Note::
    You can find documentation about serial access under :doc:`how-tos/serial_access`

.. Warning::
    Major updates are installed offline. This means no web or SSH server is running for you to monitor the upgrade.
    If something fails, you will need a secondary connection or direct access to revert to a snapshot or repair the installation.

If you choose option 12 on the console menu on latest release, you are asked if you want to upgrade to the newest
version or to the next major release. Type in the major release number (for example "19.1") and press enter.
OPNsense will download all release files for an offline upgrade (kernel, packages etc.) and reboot afterwards.

After the reboot, it will install all updates and when it is done, it will reboot again. You should then be on the
desired release.
