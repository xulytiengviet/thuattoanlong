package longfold
import ("testing";"encoding/json";"os")
func TestGold(t *testing.T){b,e:=os.ReadFile("../../spec/gold.json");if e!=nil{t.Fatal(e)};var v struct{Vectors []struct{Input,Expected string}};if e=json.Unmarshal(b,&v);e!=nil{t.Fatal(e)};for _,x:=range v.Vectors{a,e:=Fold(x.Input);if e!=nil||a!=x.Expected{t.Fatalf("%q => %q, expected %q",x.Input,a,x.Expected)}}}
