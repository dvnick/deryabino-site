<html>
<head>
<title>1</title>
</head>
<body>
<?
$db = mysql_connect( "localhost", "dvi", "orapapa" );
if (!($db)) echo mysql_error();
mysql_select_db( "hrams", $db );

$sql = "SELECT * FROM test";
$result = mysql_query( $sql );
echo "<table border='1'>";

while ( list ( $res1, $res2, $res3 ) = mysql_fetch_array( $result ) )
{
	//$data = $res2['value'];
	echo "<tr><td>".$res1."</td><td>".$res2."</td><td><img src='".$res3."' border='0'></td><tr>"; 
	//echo "<tr><td>".$res1."</td><td>".$res2."</td><tr>";
}

echo "</table>";
mysql_free_result( $result );
?>
</body>
</html>

