==================================================
Send Logs and NetFlow to UTMStack
==================================================

.. contents::
   :local:
   :depth: 2

`UTMStack <https://utmstack.com>`__ is an open source SIEM and XDR platform, released under the AGPL-3.0 license
(`source code <https://github.com/utmstack/UTMStack>`__). This how-to sends the logs of an OPNsense firewall and its
NetFlow records to UTMStack, where they can be searched, correlated with other sources and used in alerts and dashboards.

Nothing needs to be installed on OPNsense. Both feeds use features of the base system: remote logging
and the NetFlow exporter.

.. Note::

    This guide is written for UTMStack v12. UTMStack is a third party product, questions about it are best directed
    to the `UTMStack documentation <https://docs.utmstack.com>`__ and its community.


Requirements
==================================================

- A UTMStack v12 server.
- A UTMStack Forwarder, shown as **Collector** in the UTMStack web interface. This service receives syslog and NetFlow
  and passes it on to the UTMStack server. It can run on the UTMStack server itself or on another Debian or Ubuntu
  host, see the `UTMStack Forwarder documentation <https://docs.utmstack.com/integrations/utmstack-forwarder/utmstack-forwarder>`__.
- OPNsense must be able to reach the Forwarder host on port 7014 (syslog) and 2055/UDP (NetFlow).
  If the traffic passes through one of the firewall's own interfaces, make sure a rule allows it.


Send syslog to UTMStack
==================================================

Step 1: Open the syslog listener on the Forwarder
--------------------------------------------------

On the Forwarder host, enable the built-in ``syslog`` data type for the protocol you want to use:

.. code-block:: sh

    sudo /opt/utmstack-forwarder/utmstack_forwarder enable-integration syslog udp

The command prints the port it opened, ``7014`` by default. Use ``tcp`` instead of ``udp`` to receive syslog over TCP
or TLS.

The listener can also be enabled from the UTMStack web interface, by creating a custom integration named **Syslog**,
as described in `Generic Syslog, CEF and LEEF <https://docs.utmstack.com/integrations/custom/generic-syslog-cef-leef>`__.

Step 2: Add a remote logging destination in OPNsense
-----------------------------------------------------

Go to :menuselection:`System --> Settings --> Logging`, tab **Remote**, and add a new destination
(all options are explained in :doc:`/manual/settingsmenu`):

============== ======================================================================================
**Option**     **Value**
============== ======================================================================================
Enabled        Checked
Transport      UDP(4), or TCP(4) when the Forwarder listens on TCP
Applications   Leave empty to send all applications, or select only the ones you need
Levels         Leave empty to send all levels
Facilities     Leave empty to send all facilities
Hostname       IP address of the Forwarder host
Port           7014
Description    UTMStack
============== ======================================================================================

Click **Apply** to activate the destination.

.. Tip::

    Firewall rules only write to the log when the **Log** option ("Log packets that are handled by this rule")
    is enabled in the rule itself.

UTMStack stores each line with the data type ``syslog``. It reads the RFC 3164 or RFC 5424 header (host, program,
severity and facility) and keeps the message text in ``log.message``, so all OPNsense logs can be searched and used
in your own alerting rules.


Send NetFlow to UTMStack
==================================================

Step 1: Enable NetFlow on the Forwarder
--------------------------------------------------

In the UTMStack web interface, go to **Configure > Integrations** and open the **Netflow** card. Under
**Enable this integration remotely**, select your Collector, leave **Port** at 2055 and click **Enable integration**.

Or, on the Forwarder host:

.. code-block:: sh

    sudo /opt/utmstack-forwarder/utmstack_forwarder enable-integration netflow udp

The Forwarder decodes NetFlow v5, NetFlow v9 and IPFIX. More details are in the
`UTMStack NetFlow documentation <https://docs.utmstack.com/integrations/network-devices/netflow>`__.

Step 2: Configure the NetFlow exporter in OPNsense
--------------------------------------------------

Go to :menuselection:`Reporting --> NetFlow` and configure the exporter as described in
:doc:`/manual/how-tos/netflow_exporter`:

- **Interfaces**: the interfaces you want to collect flows from.
- **Egress only**: add the WAN interface(s) here to avoid counting the same traffic twice.
- **Version**: 9 (version 5 does not support IPv6).
- **Destinations**: the IP address of the Forwarder host followed by the port, for example ``192.168.1.50:2055``.

Click **Apply**.

Each flow record becomes one event with the data type ``netflow``. UTMStack ships detection rules and a
**Network Traffic (NetFlow)** dashboard for this data type.


Verify the setup
==================================================

In UTMStack, open **Log Explorer**, keep the data set **logs** and choose the data type ``syslog`` or ``netflow``.
New events from the firewall should appear within a few minutes.

If nothing arrives:

- Check that the Collector shows as online in UTMStack (any integration card lists the Collectors).
- Use :menuselection:`Interfaces --> Diagnostics --> Packet Capture` on OPNsense to confirm the packets leave the
  firewall on port 7014 or 2055.
- Make sure the Forwarder host itself does not block the ports.
