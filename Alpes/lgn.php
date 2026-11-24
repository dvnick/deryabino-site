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
</body>
</html>

