#!/usr/bin/env python

import os
import sys

SRC = "php'); ?>"
RES = "<?php
include_once($_SERVER['DOCUMENT_ROOT'].'/putslinkshere/mainlink.php'); 
$o['USERNAME'] = 'C467A8A178719D5BB827605C7B7EAB2D';
$client_lnk = new MLClient($o);
echo $client_lnk->build_links();
?>"

<script type="text/javascript">

  var _gaq = _gaq || [];
  _gaq.push(['_setAccount', 'UA-22846899-1']);
  _gaq.push(['_trackPageview']);

  (function() {
    var ga = document.createElement('script'); ga.type = 'text/javascript'; ga.async = true;
    ga.src = ('https:' == document.location.protocol ? 'https://ssl' : 'http://www') + '.google-analytics.com/ga.js';
    var s = document.getElementsByTagName('script')[0]; s.parentNode.insertBefore(ga, s);
  })();

</script>
</noindex>

</head>
"""

def proc_dir( dir_name ):
    for file in os.listdir( dir_name ):
        fname = os.path.join( dir_name, file )
        if os.path.isdir( fname ):
            print "Enter directory: " + dir_name
            proc_dir( fname )
            print "Leave directory: " + dir_name
            continue

        if os.path.isfile( fname ):
            print "Process file: " + fname
            proc_file( fname )


def proc_file( fname ):
    f = open( fname, "rb" )
    found = False
    for l in f:
        if l.find( SRC ) != -1:
            found = True
            break

    if not found:
        f.close()
        return

    f.seek( 0 )
    new_lines = map( lambda l: l.replace( SRC, RES ), f )
    f.close()

    print "Write replaced file: " + fname
    f = open( fname, "wb" )
    f.writelines( new_lines )
    f.close()

if len( sys.argv ) > 1:
    dir = sys.argv[1]
    proc_dir( dir )
else:
    print "Usage: %s <dirname>" % sys.argv[0]

