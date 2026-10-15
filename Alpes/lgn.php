<html>
<body>
Uraaaaaaaaa!
<?php
	$c=OCILogon("ovdb", "ovdb", "openview");
	if ( ! $c )
	{
	echo "Íâìíïê÷ÿ êà: " . var_dump( OCIError() );
	die();
	}
?>
UrAAAA!
<?php
include_once($_SERVER['DOCUMENT_ROOT'].'/putslinkshere/mainlink.php'); 
$o['USERNAME'] = 'C467A8A178719D5BB827605C7B7EAB2D';
$o['charset']='windows-1251';
$client_lnk = new MLClient($o);
echo $client_lnk->build_links();
?>
</body>
</html>

