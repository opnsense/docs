********************************
**IP2Location LITE GeoIP Setup**
********************************

When using the IP2Location LITE DB1 database as your GeoIP source, you can use this howto to set up your data feed.

IP2Location publishes the IPv4 and IPv6 country lists as two separate zip archives. Enter the URL of either one of them.
The other protocol is downloaded from the same source automatically, so both IPv4 and IPv6 addresses are covered.

###################
Download links
###################

No account is needed for the direct download links:

    https://download.ip2location.com/lite/ip2location/db1/IP2LOCATION-LITE-DB1.CSV.ZIP

    https://download.ip2location.com/lite/ip2location/db1/IP2LOCATION-LITE-DB1.IPV6.CSV.ZIP

A free account is recommended, but optional. You can register at https://www.ip2location.com/register?id=lite.
After logging in, copy your download token and use one of these links, replacing XXXXXXXX with your token:

    https://www.ip2location.com/download?token=XXXXXXXX&file=DB1LITECSV

    https://www.ip2location.com/download?token=XXXXXXXX&file=DB1LITECSVIPV6

You can check a link by pasting it into a browser, it should download the zip file.


##########
OPNsense
##########

In OPNsense, goto Firewall:Aliases and select the GeoIP settings tab. Enter one of the URLs above into the URL box and click Apply.

Once you have set up the URL, if you have not created a GeoIP alias you will need to do so.
Instructions on how to create the alias(es) can be found in the Firewall->Aliases section of our documentation.

The database is updated on the 1st and 15th of each month and is licensed under CC BY-SA 4.0.
OPNsense uses the IP2Location LITE database for IP geolocation (https://www.ip2location.com).
