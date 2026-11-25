<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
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
 x="  ‘ўҐа­гвм ўбҐ   ";
 if (z==x)
  {
   document.getElementById('IDExp1').value="ђ §ўҐа­гвм ўбҐ";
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
    // ђ §ўҐа­гвм ўбҐ
     tr.nextSibling.className='';
            tr=tr.nextSibling;
   break;
   case 2:
    // ‘ўҐа­гвм ўбҐ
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
         document.getElementById('timg'+k2).alt="ђ §ўҐа­гвм";
 document.getElementById('timg'+k2).title="ђ §ўҐа­гвм";
}
 else
  {
         document.getElementById('timg'+k2).src="../img/m_up.gif";
         document.getElementById('timg'+k2).alt="‘ўҐа­гвм";
 document.getElementById('timg'+k2).title="‘ўҐа­гвм";
  }
 }
}
--></SCRIPT>

<td width=35% align=left>
        <A href="javascript:ClickBrunch(0, 0)" ><IMG img src="../img/m_down.gif"
title="ђ §ўҐа­гвм " alt="ђ §ўҐа­гвм"                            name="timng0" id="timg0" width=9
height=9 hspace=5 border=0 align=middle></A>
        <a href='../hrams/regions/astrahan.htm'><b>Ђае ­ЈҐ«мбЄ п ®Ў« бвм</b></a>
</td>


</body>
</html>

