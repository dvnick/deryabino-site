<html>
<head>
</head>
<body>
hello
<?
echo "Hello";
$db = mysql_connect( "localhost", "dvi", "orapapa" );
if (!($db)) echo "Cannot connect to DB"
else echo "Connected";
mysql_select_db( "hrams", $db );

$sql = "SELECT * FROM test";
$result = mysql_query( $sql );
echo "<table border='1'>";
//var_dump(mysql_fetch_array( $result ));

/*/while ( list ( $res1, $res2 ) = mysql_fetch_array( $result ) )
{
	//$data = $res2['value'];
	echo "<tr><td>".$res1."</td><td>".$res2."</td><tr>"; 
}
*/
mysql_fetch_array($result);
echo $result[0];
//echo "</table>";
mysql_free_result( $result );
?>
</body>
</html>

