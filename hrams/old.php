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
//var_dump(mysql_fetch_array( $result ));

while ( list ( $res1, $res2, $res3 ) = mysql_fetch_array( $result ) )
{
	//$data = $res2['value'];
	echo "<tr><td>".$res1."</td><td>".$res2."</td><td>".$res3."</td><tr>"; 
	//echo "<tr><td>".$res1."</td><td>".$res2."</td><tr>";
}

//mysql_fetch_array($result);
//echo $result[0];
echo "</table>";
mysql_free_result( $result );
?>
</body>
</html>

