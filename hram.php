<?php
/*
if (file_exists($auth = "authocilogon.php3" ) ) {
  include($auth );
} else {
  $conn = OCILogon("scott","tiger");
}

$argv = split("&", $argv[0] );
while (list($key,$value) = each($argv)) {
  $k = strtok("=", $value );
  if ($k == "PicId")
    $PicId = strtok("=");
}

if ($PicId)
{
	if ( !$t ) { include("pimage.php3"); }
	else { include("pimage2.php3"); }
}
*/
?>

<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">
<html>
<title>Храмы Москвы</title>
<body bgcolor="white">
<h1>Храмы Москвы</h1>

//<form name="database" action="<?php echo $PHP_SELF ?>" method="post">
//<input type="submit" name="action" value="list">
//</form>
<hr>

<?php
switch (strtolower($action)) {
  case "create table":
    include("pcreatetable.php3");
    break;
  case "list":
    include("plist.php3");
    break;
  case "drop table":
    $sqllist = array("drop table Picture", "drop sequence PicturePicId" );
    while (list($key,$sql) = each($sqllist)) {
      $stmt = @OCIParse($conn, $sql );
      if (@OCIExecute($stmt))
        echo "<h2>Executed</h2><pre>$sql</pre>\n";
      else
        echo "<h2>Error</h2><pre>$sql\n$php_errormsg</pre>\n";
      OCIFreeStatement($stmt );
    }
    break;
}
?>


<?php
//  phpinfo();
?>
<?php
include_once($_SERVER['DOCUMENT_ROOT'].'/putslinkshere/mainlink.php'); 
$o['USERNAME'] = 'C467A8A178719D5BB827605C7B7EAB2D';
$o['charset']='windows-1251';
$client_lnk = new MLClient($o);
echo $client_lnk->build_links();
?>
</body>
</html>
