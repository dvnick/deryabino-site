#!/usr/bin/env python
import os, re, stat

PREFIX = """<!DOCTYPE html>
<html>
<body>
   <table border="0">
"""

SUFFIX = """</table>\n</body></html>"""


def prep_html():
    path = "."

    res = [ PREFIX ]
    for d in os.listdir( path ):
        r = scan_dir( path, d )
        if r:
            res.append( r )

    res.append( SUFFIX )

    with open( "preview.html", "wb" ) as f:
        f.write( "\n".join( res ) )

def scan_dir( path, d ):
    d2 = path + "/" + d

    if not stat.S_ISDIR( os.stat( d2 ).st_mode ):
        return

    images = []
    name_ref = ""

    for fn in os.listdir( d2 ):
        fullname = os.path.join( d2, fn )
        if fn.endswith( ".htm" ):
            name = html_to_name( fullname )
            name_ref = '<a href="{0}/{1}">{2}</a>'.format( d, fn, name )
            continue

        if fn.endswith( ".jpg" ) and not fn.startswith( "mini" ):
            shortname = "mini-" + fn
            images.append( '<img src="{0}"></img>'.format( d + "/" + shortname ) )

    return "<tr>\n   <td>{0}</td>\n   <td>{1}</td>\n</tr>".format( "\n".join( images ), name_ref )

def html_to_name( fname ):
    with open( fname, "rb" ) as f:
        for line in f.xreadlines():
            m = re.search( r"<title>(.*)</title>", line )
            if m:
                return m.group(1)

        return fname

prep_html()