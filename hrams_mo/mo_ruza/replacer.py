#!/usr/bin/env python

import os
import sys

SRC = "deryabino"
RES = "deryabino"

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

