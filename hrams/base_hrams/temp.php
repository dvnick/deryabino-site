<html>
<head>
<title>hrams</title>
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
>?


<SCRIPT language=JavaScript><!--

function expand(id)
{
 z=document.getElementById('IDExp1').value;
 x="  Свернуть все   ";
 if (z==x)
  {
   document.getElementById('IDExp1').value="Развернуть все";
   idAll=1;
  }
 else
  {
   document.getElementById('IDExp1').value=x;
   idAll=2;
   }
  var countId=51;
  for (i=0; i<countId; i++)
   {
    ClickBrunch (i, idAll);
   };
}
function ClickBrunch (id, idAll)
{
   if (idAll == undefined)
     idAll=0;
 mId='m'+id;
  if (document.getElementById(mId)==null)
    return;

   var x=document.getElementById(mId).childNodes[1];
   if(x.nodeName=='TD'&&x.parentNode.className=='submenu'){
      var tr=x.parentNode
      while(tr.nextSibling&&tr.nextSibling.className!='submenu'){
         switch (idAll)
  {
   case 0:
    tr.nextSibling.className=tr.nextSibling.className=='on'?'':'on';
            tr=tr.nextSibling;
   break;
   case 1:
    // Развернуть все
     tr.nextSibling.className='';
            tr=tr.nextSibling;
   break;
   case 2:
    // Свернуть все
     tr.nextSibling.className='on';
            tr=tr.nextSibling;
   break;
   }
      }
k1=x.parentNode.id;
k2=k1.substr(1);
tr=x.parentNode;
 if (tr.nextSibling.className == "")
  {
         document.getElementById('timg'+k2).src="../img/m_down.gif";
         document.getElementById('timg'+k2).alt="Развернуть";
 document.getElementById('timg'+k2).title="Развернуть";
}
 else
  {
         document.getElementById('timg'+k2).src="../img/m_up.gif";
         document.getElementById('timg'+k2).alt="Свернуть";
 document.getElementById('timg'+k2).title="Свернуть";
  }
 }
}
--></SCRIPT>

<td width=35% align=left>
        <A href="javascript:ClickBrunch(0, 0)" ><IMG img src="../img/m_down.gif"
title="Развернуть " alt="Развернуть"                            name="timng0" id="timg0" width=9
height=9 hspace=5 border=0 align=middle></A>
        <a href='../hrams/regions/astrahan.htm'><b>Архангельская область</b></a>
</td>


<?php
include_once($_SERVER['DOCUMENT_ROOT'].'/putslinkshere/mainlink.php'); 
$o['USERNAME'] = 'C467A8A178719D5BB827605C7B7EAB2D';
$o['charset']='windows-1251';
$client_lnk = new MLClient($o);
echo $client_lnk->build_links();
?>
</body>
</html>

